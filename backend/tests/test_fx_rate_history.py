"""Daily exchange rates kept for converting old overseas prices."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.models import FxRateHistory
from app.db.session import Base, get_db
from app.infrastructure.ttl_cache import PUBLIC_PRICE_CACHE
from app.pricing import fx_rates
from app.web.routers import prices

RATES = {"USD": {"rate": 157.2}, "HKD": {"rate": 20.21}, "CNY": {"rate": 21.9}, "EUR": {"rate": 170.5}}


@pytest.fixture
def factory():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine)
    engine.dispose()


def test_one_row_per_currency_and_day_last_fetch_wins(factory):
    with factory() as db:
        assert fx_rates.record_daily_rates(db, RATES, date(2026, 12, 21)) == 4
        db.commit()
        fx_rates.record_daily_rates(db, {**RATES, "USD": {"rate": 158.0}}, date(2026, 12, 21))
        db.commit()
        rows = {(row.day, row.currency): row.rate for row in db.query(FxRateHistory)}
        assert len(rows) == 4 and rows[(date(2026, 12, 21), "USD")] == 158.0


def test_bad_or_missing_rates_are_skipped(factory):
    with factory() as db:
        written = fx_rates.record_daily_rates(db, {"USD": {"rate": "x"}, "HKD": {"rate": 0}, "CNY": {}, "EUR": {"rate": 170}},
                                              date(2026, 12, 21))
        db.commit()
        assert written == 1 and [row.currency for row in db.query(FxRateHistory)] == ["EUR"]


def test_default_day_is_today_in_japan(factory):
    with factory() as db:
        fx_rates.record_daily_rates(db, RATES)
        db.commit()
        assert db.query(FxRateHistory).first().day == datetime.now(ZoneInfo("Asia/Tokyo")).date()


def test_rates_on_uses_the_closest_earlier_day(factory):
    with factory() as db:
        fx_rates.record_daily_rates(db, RATES, date(2026, 12, 19))
        fx_rates.record_daily_rates(db, {"USD": {"rate": 160.0}}, date(2026, 12, 21))
        db.commit()
        assert fx_rates.rates_on(db, date(2026, 12, 20)) == {"USD": 157.2, "HKD": 20.21, "CNY": 21.9, "EUR": 170.5}
        assert fx_rates.rates_on(db, date(2026, 12, 21))["USD"] == 160.0
        assert fx_rates.rates_on(db, date(2026, 12, 18)) == {}


def test_update_and_record_writes_today(factory, monkeypatch):
    monkeypatch.setattr(fx_rates, "update_fx_rates", lambda: {"rates": RATES, "last_updated": "now"})
    import app.db.session as session_module
    monkeypatch.setattr(session_module, "SessionLocal", factory)
    assert fx_rates.update_and_record()["last_updated"] == "now"
    with factory() as db:
        assert db.query(FxRateHistory).count() == 4


def test_fx_history_api(factory):
    today = datetime.now(ZoneInfo("Asia/Tokyo")).date()
    with factory() as db:
        fx_rates.record_daily_rates(db, RATES, today - timedelta(days=1))
        fx_rates.record_daily_rates(db, {"USD": {"rate": 158.0}}, today)
        fx_rates.record_daily_rates(db, RATES, today - timedelta(days=200))
        db.commit()
    app = FastAPI()
    app.include_router(prices.router, prefix="/api/v1")

    def override():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    PUBLIC_PRICE_CACHE.clear()
    body = TestClient(app).get("/api/v1/prices/fx-history", params={"days": 30}).json()
    assert [entry["day"] for entry in body["days"]] == [(today - timedelta(days=1)).isoformat(), today.isoformat()]
    assert body["days"][0]["HKD"] == 20.21 and body["days"][1] == {"day": today.isoformat(), "USD": 158.0}
    assert TestClient(app).get("/api/v1/prices/fx-history", params={"days": 0}).status_code == 422
    PUBLIC_PRICE_CACHE.clear()
