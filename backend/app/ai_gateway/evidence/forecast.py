"""Next week's best price: "17 Pro 256 は来週いくらになる？".

A straight line (ordinary least squares) through the last 30 days of daily
best prices is extended ``HORIZON_DAYS`` ahead.  The range around it is
``BAND_SIGMAS`` times the typical distance of the past days from the line,
never narrower than ``MIN_BAND_PERCENT`` of the price.

No number is given when it would be a guess:

- ``insufficient_data``: fewer than ``MIN_POINTS`` days or a span under
  ``MIN_SPAN_DAYS`` (just after a launch the line says more about the launch);
- ``no_clear_trend``: the line explains less than ``MIN_R2`` of the movement
  (R² — 1 means every day sits on the line, 0 means the line explains nothing)
  and moves less than ``FLAT_PERCENT`` a week, i.e. prices jump around a level.

Amounts are rounded to ``ROUND_TO`` yen so the answer does not pretend to more
precision than the method has.
"""

from __future__ import annotations

from datetime import date, timedelta
from math import sqrt

HORIZON_DAYS = 7
WINDOW_DAYS = 30
MIN_POINTS = 10
MIN_SPAN_DAYS = 14
MIN_R2 = 0.4
FLAT_PERCENT = 1.0
BAND_SIGMAS = 1.5
MIN_BAND_PERCENT = 1.0
ROUND_TO = 1000


def _round(value: float) -> int:
    return int(round(value / ROUND_TO) * ROUND_TO)


def _fit(xs: list[int], ys: list[int]) -> tuple[float, float, float, float]:
    """Slope, intercept, R² and residual standard deviation of the least-squares line."""
    n = len(xs)
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x
    residuals = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    ss_res = sum(r * r for r in residuals)
    ss_tot = sum((y - mean_y) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot else 1.0
    sigma = sqrt(ss_res / (n - 2)) if n > 2 else 0.0
    return slope, intercept, r2, sigma


def forecast_week(points: list[tuple[date, int]], today: date | None = None) -> dict:
    """``points``: (day, best price that day), as for summarise_trend."""
    by_day = {day: int(price) for day, price in points if price and price > 0}
    series = sorted(item for item in by_day.items() if today is None or item[0] <= today)
    if not series:
        return {"status": "insufficient_data", "days_of_data": 0}
    latest_day, latest_price = series[-1]
    window = [item for item in series if item[0] >= latest_day - timedelta(days=WINDOW_DAYS)]
    span = (window[-1][0] - window[0][0]).days
    if len(window) < MIN_POINTS or span < MIN_SPAN_DAYS:
        return {"status": "insufficient_data", "days_of_data": len(window)}

    origin = window[0][0]
    xs = [(day - origin).days for day, _ in window]
    ys = [price for _, price in window]
    slope, intercept, r2, sigma = _fit(xs, ys)
    weekly_percent = slope * 7 / latest_price * 100
    if r2 < MIN_R2 and abs(weekly_percent) < FLAT_PERCENT:
        return {"status": "no_clear_trend", "days_of_data": len(window), "r2": round(r2, 2)}

    target_x = (latest_day - origin).days + HORIZON_DAYS
    predicted = max(intercept + slope * target_x, 0)
    half_band = max(BAND_SIGMAS * sigma, predicted * MIN_BAND_PERCENT / 100)
    estimate = _round(predicted)
    change_percent = (estimate - latest_price) / latest_price * 100
    direction = "flat" if abs(change_percent) < FLAT_PERCENT else "up" if estimate > latest_price else "down"
    return {
        "status": "ok",
        "days_of_data": len(window),
        "target_date": (latest_day + timedelta(days=HORIZON_DAYS)).isoformat(),
        "latest_price": latest_price,
        "predicted": estimate,
        "low": max(_round(predicted - half_band), 0),
        "high": _round(predicted + half_band),
        "change": estimate - latest_price,
        "change_percent": round(change_percent, 1),
        "direction": direction,
        "r2": round(r2, 2),
    }
