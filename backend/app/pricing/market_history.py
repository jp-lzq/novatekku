"""Daily best buyback price in Japan, Hong Kong and the US, all in yen, for one phone.

Used by the price trend chart on the Prices page (overseas tabs).

- Japan: each day's best accepted store price (outliers removed the same way as
  the AI price evidence, see ai_gateway.evidence.loaders.daily_best_from_history).
- Hong Kong / US: each day's highest collected price over all colours.
- Yen: converted with the rate of that day (fx_rate_history).  Days before the
  first recorded rate use the earliest recorded rate, or today's rate when none
  is recorded yet; those days are flagged ``fx_estimated`` so the chart can say so.
"""

from __future__ import annotations

from bisect import bisect_right
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.ai_gateway.evidence.loaders import daily_best_from_history
from app.ai_gateway.evidence.matching import normalise_capacity
from app.db.models import FxRateHistory, MarketPrice, PriceHistory, Product
from app.pricing.market_average import _price_ceiling

JST = ZoneInfo("Asia/Tokyo")
MARKETS = ("hk", "us")
MAX_DAYS = 365


def _jst_day(value: datetime) -> date:
    if value.tzinfo is None:
        return value.date()  # naive timestamps are stored in Japan time
    return value.astimezone(JST).date()


def daily_market_best(rows: list[tuple[str, datetime, int, str]]) -> dict[str, dict[date, tuple[int, str]]]:
    """rows (market, collected_at, price, currency) -> market -> day -> (highest price, currency)."""
    best: dict[str, dict[date, tuple[int, str]]] = {}
    for market, collected_at, price, currency in rows:
        if not price or price <= 0:
            continue
        day = _jst_day(collected_at)
        current = best.setdefault(market, {}).get(day)
        if current is None or price > current[0]:
            best[market][day] = (int(price), currency)
    return best


class RateBook:
    """Yen per unit of a currency on a day, from the recorded daily rates."""

    def __init__(self, records: list[tuple[date, str, float]], current: dict[str, float]):
        self.days: dict[str, list[date]] = {}
        self.rates: dict[str, list[float]] = {}
        for day, currency, rate in sorted(records):
            self.days.setdefault(currency, []).append(day)
            self.rates.setdefault(currency, []).append(float(rate))
        self.current = current

    def on(self, currency: str, day: date) -> tuple[float | None, bool]:
        """(rate, estimated): the last record on or before ``day``, else the earliest one, else today's."""
        if currency == "JPY":
            return 1.0, False
        days = self.days.get(currency)
        if days:
            index = bisect_right(days, day) - 1
            if index >= 0:
                return self.rates[currency][index], False
            return self.rates[currency][0], True
        rate = self.current.get(currency)
        return (float(rate), True) if rate else (None, True)


def build_series(japan: list[tuple[date, int]], markets: dict[str, dict[date, tuple[int, str]]],
                 rates: RateBook, since: date) -> list[dict]:
    """One entry per day that has any price: {day, jp, hk: {price, currency, jpy}, us: …, fx_estimated}."""
    days = {day for day, _ in japan if day >= since}
    for series in markets.values():
        days.update(day for day in series if day >= since)
    japan_by_day = dict(japan)
    result = []
    for day in sorted(days):
        entry: dict = {"day": day.isoformat(), "jp": japan_by_day.get(day)}
        estimated = False
        for market in MARKETS:
            quote = markets.get(market, {}).get(day)
            if quote is None:
                entry[market] = None
                continue
            price, currency = quote
            rate, guessed = rates.on(currency, day)
            estimated = estimated or guessed
            entry[market] = {"price": price, "currency": currency, "jpy": int(round(price * rate)) if rate else None}
        entry["fx_estimated"] = estimated
        result.append(entry)
    return result


def japan_product_ids(db: Session, model: str, capacity: str) -> list[Product]:
    return [product for product in db.query(Product).filter(Product.model == model).all()
            if normalise_capacity(product.capacity) == capacity]


def market_history(db: Session, model: str, capacity: str, days: int, current_rates: dict[str, float]) -> dict:
    capacity = normalise_capacity(capacity) or capacity
    today = datetime.now(JST).date()
    since = today - timedelta(days=days - 1)
    start = datetime.combine(since, datetime.min.time(), tzinfo=JST)

    products = japan_product_ids(db, model, capacity)
    japan: list[tuple[date, int]] = []
    if products:
        ceiling = max(_price_ceiling(product) for product in products)
        points = [(row.store_id, row.recorded_at, row.price) for row in db.query(
            PriceHistory.store_id, PriceHistory.recorded_at, PriceHistory.price,
        ).filter(PriceHistory.product_id.in_([product.id for product in products]),
                 PriceHistory.recorded_at >= start.replace(tzinfo=None))]
        japan = daily_best_from_history(points, ceiling=ceiling)

    market_rows = [
        (row.market, row.collected_at, row.price, row.currency)
        for row in db.query(MarketPrice.market, MarketPrice.collected_at, MarketPrice.price, MarketPrice.currency, MarketPrice.capacity)
        .filter(MarketPrice.model == model, MarketPrice.market.in_(MARKETS), MarketPrice.collected_at >= start)
        if normalise_capacity(row.capacity) == capacity
    ]
    records = [(row.day, row.currency, row.rate) for row in db.query(FxRateHistory)]
    series = build_series(japan, daily_market_best(market_rows), RateBook(records, current_rates), since)
    return {
        "model": model,
        "capacity": capacity,
        "days": days,
        "jp_product_id": products[0].id if products else None,
        "series": series,
    }
