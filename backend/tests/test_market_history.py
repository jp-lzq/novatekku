"""Price trend data: daily best in Japan, Hong Kong and the US, in yen at each day's rate."""

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.models import FxRateHistory, MarketPrice, PriceHistory, Product, Store
from app.db.session import Base, get_db
from app.infrastructure.ttl_cache import PUBLIC_PRICE_CACHE
from app.pricing.market_history import RateBook, build_series, daily_market_best
from app.web.routers import prices

JST = ZoneInfo("Asia/Tokyo")


def test_daily_market_best_keeps_each_days_highest_colour_in_japan_days():
    late_utc = datetime(2026, 12, 20, 16, 0, tzinfo=timezone.utc)  # 01:00 on 12/21 in Japan
    rows = [("hk", datetime(2026, 12, 20, 4, 30, tzinfo=timezone.utc), 15600, "HKD"),
            ("hk", datetime(2026, 12, 20, 8, 0, tzinfo=timezone.utc), 15660, "HKD"),
            ("hk", late_utc, 15000, "HKD"),
            ("us", datetime(2026, 12, 20, 6, 0, tzinfo=timezone.utc), 960, "USD"),
            ("us", datetime(2026, 12, 20, 6, 0, tzinfo=timezone.utc), 0, "USD")]
    best = daily_market_best(rows)
    assert best["hk"] == {date(2026, 12, 20): (15660, "HKD"), date(2026, 12, 21): (15000, "HKD")}
    assert best["us"] == {date(2026, 12, 20): (960, "USD")}


def test_rate_book():
    book = RateBook([(date(2026, 12, 21), "USD", 161.66), (date(2026, 12, 23), "USD", 160.0)], {"USD": 159.0, "HKD": 20.5})
    assert book.on("USD", date(2026, 12, 22)) == (161.66, False)
    assert book.on("USD", date(2026, 12, 23)) == (160.0, False)
    assert book.on("USD", date(2026, 11, 1)) == (161.66, True)  # before the first record: earliest one, flagged
    assert book.on("HKD", date(2026, 11, 1)) == (20.5, True)  # never recorded: today's rate, flagged
    assert book.on("EUR", date(2026, 11, 1)) == (None, True)
    assert book.on("JPY", date(2026, 11, 1)) == (1.0, False)


def test_build_series():
    since = date(2026, 12, 20)
    japan = [(date(2026, 12, 19), 360000), (date(2026, 12, 20), 350000), (date(2026, 12, 21), 349000)]
    markets = {"hk": {date(2026, 12, 20): (15660, "HKD")}, "us": {date(2026, 12, 21): (1605, "USD")}}
    book = RateBook([(date(2026, 12, 21), "USD", 161.66), (date(2026, 12, 21), "HKD", 20.63)], {})
    series = build_series(japan, markets, book, since)
    assert [entry["day"] for entry in series] == ["2026-12-20", "2026-12-21"]
    assert series[0] == {"day": "2026-12-20", "jp": 350000, "hk": {"price": 15660, "currency": "HKD", "jpy": 323066},
                         "us": None, "fx_estimated": True}
    assert series[1]["us"] == {"price": 1605, "currency": "USD", "jpy": 259464} and series[1]["fx_estimated"] is False
    assert series[1]["hk"] is None


def test_market_history_api():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    today = datetime.now(JST).date()
    noon = lambda days_ago: datetime.combine(today - timedelta(days=days_ago), datetime.min.time()) + timedelta(hours=12)  # noqa: E731
    with Session() as db:
        product = Product(name="iPhone Duo 256GB", model="iPhone Duo", capacity="256GB", retail_price=364800)
        stores = [Store(name=f"店{index}") for index in range(3)]
        db.add_all([product, *stores])
        db.commit()
        for days_ago, values in ((1, (350000, 349000, 348000)), (0, (351000, 350000, 349500))):
            for store, price in zip(stores, values):
                db.add(PriceHistory(product_id=product.id, store_id=store.id, price=price, recorded_at=noon(days_ago)))
        for days_ago, price in ((1, 15600), (0, 15660)):
            db.add(MarketPrice(market="hk", source="test", model="iPhone Duo", capacity="256", color_code="white", price=price,
                               currency="HKD", collected_at=datetime.now(timezone.utc) - timedelta(days=days_ago)))
        db.add(MarketPrice(market="hk", source="test", model="iPhone Duo", capacity="512", color_code="white", price=99999,
                           currency="HKD", collected_at=datetime.now(timezone.utc)))
        db.add(FxRateHistory(day=today, currency="HKD", rate=20.0))
        db.commit()
        product_id = product.id

    app = FastAPI()
    app.include_router(prices.router, prefix="/api/v1")

    def override():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    PUBLIC_PRICE_CACHE.clear()
    body = TestClient(app).get("/api/v1/prices/market-history", params={"model": "iPhone Duo", "capacity": "256GB", "days": 30}).json()
    assert body["capacity"] == "256" and body["jp_product_id"] == product_id
    last = body["series"][-1]
    assert last["day"] == today.isoformat() and last["jp"] == 351000
    assert last["hk"] == {"price": 15660, "currency": "HKD", "jpy": 313200} and last["fx_estimated"] is False
    assert body["series"][-2]["fx_estimated"] is True  # yesterday has no recorded rate yet
    assert all((entry["hk"] or {}).get("price") != 99999 for entry in body["series"])  # other capacity
    empty = TestClient(app).get("/api/v1/prices/market-history", params={"model": "iPhone 99", "capacity": "256"}).json()
    assert empty["series"] == [] and empty["jp_product_id"] is None
    assert TestClient(app).get("/api/v1/prices/market-history", params={"model": "x", "capacity": "256", "days": 2}).status_code == 422
    PUBLIC_PRICE_CACHE.clear()
    engine.dispose()
