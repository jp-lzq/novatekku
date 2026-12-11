"""Next week's best price from the daily history."""

from datetime import date, timedelta

import pytest

from app.ai_gateway.evidence import build_price_evidence
from app.ai_gateway.evidence.forecast import MIN_POINTS, forecast_week
from app.ai_gateway.evidence.render import LABELS, forecast_line
from app.ai_gateway.understanding import understand
from app.ai_gateway.verify.facts import known_values

TODAY = date(2026, 12, 11)


def line(start_price, per_day, days=30, noise=()):
    """A daily series ending today; ``noise`` adds a repeating wobble."""
    return [(TODAY - timedelta(days=days - 1 - i), int(start_price + per_day * i + (noise[i % len(noise)] if noise else 0)))
            for i in range(days)]


def test_falling_line():
    result = forecast_week(line(200000, -300))
    assert result["status"] == "ok" and result["direction"] == "down"
    assert result["latest_price"] == 200000 - 300 * 29
    assert result["predicted"] == 189000  # 191,300 - 7 x 300 = 189,200, rounded to 1,000 yen
    assert result["change"] == 189000 - 191300 and result["change_percent"] == -1.2
    assert result["low"] < result["predicted"] < result["high"]
    assert result["target_date"] == "2026-12-18" and result["r2"] == 1.0


def test_rising_line():
    result = forecast_week(line(150000, 400))
    assert result["status"] == "ok" and result["direction"] == "up" and result["predicted"] > result["latest_price"]


def test_band_is_at_least_one_percent_on_a_perfect_line():
    result = forecast_week(line(200000, -300))
    assert result["high"] - result["low"] >= 2 * 1890 - 1000  # ±1% of ~189,000, after rounding


def test_noise_widens_the_band():
    quiet = forecast_week(line(200000, -500))
    noisy = forecast_week(line(200000, -500, noise=(4000, -4000, 3000, -3000)))
    assert noisy["status"] == "ok"
    assert noisy["high"] - noisy["low"] > quiet["high"] - quiet["low"]


def test_no_clear_trend():
    result = forecast_week(line(200000, 0, noise=(3000, -3000, 2000, -2500, 500)))
    assert result["status"] == "no_clear_trend" and "predicted" not in result


@pytest.mark.parametrize("points", [
    [],
    line(200000, -300, days=MIN_POINTS - 1),
    [(TODAY - timedelta(days=i), 200000 - i) for i in range(12)],  # 12 days, span 11 < 14
])
def test_insufficient_data(points):
    assert forecast_week(points)["status"] == "insufficient_data"


def test_days_after_today_and_bad_prices_are_ignored():
    points = line(200000, -300) + [(TODAY + timedelta(days=1), 999999), (TODAY - timedelta(days=40), 0)]
    assert forecast_week(points, TODAY) == forecast_week(line(200000, -300), TODAY)


def test_only_the_last_30_days_are_used():
    old_spike = [(TODAY - timedelta(days=60 + i), 400000) for i in range(10)]
    assert forecast_week(old_spike + line(200000, -300))["predicted"] == 189000


def test_never_negative():
    result = forecast_week(line(40000, -1300))  # 30 days of steep falls end near 2,300 yen
    assert result["status"] == "ok" and result["predicted"] == 0 and result["low"] == 0

ROWS = [{"model": "iPhone 17 Pro", "capacity": "256", "store": "森森買取", "price": 191300, "retail_price": 219800}]


def evidence(message, history):
    return build_price_evidence(understand(message).to_dict(), ROWS, daily_best={("iPhone 17 Pro", "256"): history},
                                today=TODAY)


def test_evidence_and_render_for_timing_questions():
    result = evidence("17 pro 256 来週いくらになる？", line(200000, -300))
    assert result["intent"] == "sell_timing"
    entry = result["items"][0]["capacities"][0]
    assert entry["forecast"]["predicted"] == 189000
    ja = [text for text in result["lines"]["ja"] if "予測" in text]
    assert ja and ja[0].startswith("iPhone 17 Pro 256GB: 12/18予測 ¥189,000")
    assert any("forecast for 12/18" in text for text in result["lines"]["en"])
    assert any("12/18预测" in text for text in result["lines"]["zh"])


def test_forecast_line_only_for_timing_questions():
    result = evidence("17 pro 256 いくら", line(200000, -300))
    assert not any("予測" in text for text in result["lines"]["ja"])


def test_forecast_line_without_a_forecast():
    entry = {"capacity": "256", "forecast": {"status": "no_clear_trend"}}
    assert forecast_line("iPhone 17 Pro", entry, LABELS["ja"]) == "iPhone 17 Pro 256GB: 来週の予測：はっきりした傾向がないため予測なし"
    assert forecast_line("iPhone 17 Pro", {"capacity": "256"}, LABELS["ja"]) is None


def test_forecast_amounts_are_known_facts():
    values = known_values(evidence("17 pro 256 来週いくらになる？", line(200000, -300)))
    forecast = evidence("17 pro 256 来週いくらになる？", line(200000, -300))["items"][0]["capacities"][0]["forecast"]
    for key in ("predicted", "low", "high", "change"):
        assert ("JPY", abs(forecast[key])) in values
