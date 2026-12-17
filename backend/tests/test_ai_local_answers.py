"""Local answers written from the price evidence."""

from datetime import date, timedelta

import pytest

from app.ai_gateway.context import resolve_message
from app.ai_gateway.evidence import build_price_evidence
from app.ai_gateway.understanding import understand
from app.ai_gateway.verify import verify_answer
from app.ai_gateway.answers.evidence_answer import answer_from_evidence, capacity_label, yen

TODAY = date(2026, 11, 12)
ROWS = [
    {"model": "iPhone 17 Pro", "capacity": "256", "store": "携帯空間", "price": 175500, "retail_price": 194800},
    {"model": "iPhone 17 Pro", "capacity": "256", "store": "アキモバ", "price": 172000, "retail_price": 194800},
    {"model": "iPhone 17 Pro", "capacity": "256", "store": "森森買取", "price": 168000, "retail_price": 194800},
    {"model": "iPhone 17 Pro", "capacity": "512", "store": "携帯空間", "price": 203500, "retail_price": 229800},
    {"model": "iPhone 17 Pro", "capacity": "1TB", "store": "ゲストモバイル", "price": 219200, "retail_price": 264800},
    {"model": "iPhone 16e", "capacity": "128", "store": "買取楽園", "price": 90000, "retail_price": 99800},
    {"model": "iPhone 16e", "capacity": "128", "store": "アキモバ", "price": 87000, "retail_price": 99800},
]
MARKETS = [{"market": "hk", "model": "iPhone 17 Pro", "capacity": "256", "color_code": "silver", "price": 9000,
            "currency": "HKD", "offers": 1}]
DAILY = {("iPhone 17 Pro", "256"): [(TODAY - timedelta(days=14), 180000), (TODAY - timedelta(days=7), 178000), (TODAY, 175500)]}


def ev(message, history=None):
    understanding = resolve_message(message, history or []) if history else understand(message).to_dict()
    evidence = build_price_evidence(understanding, ROWS, daily_best=DAILY, market_rows=MARKETS,
                                    fx_rates={"HKD": {"rate": 20.0}}, today=TODAY)
    return evidence, understanding["intent"]


def reply(message, language="ja", history=None):
    evidence, intent = ev(message, history)
    return answer_from_evidence(evidence, intent, language)


def test_single_capacity_lists_the_top_stores():
    text = reply("iPhone 17 Pro 256GB はいくら？")
    assert "1) 携帯空間 175,500円" in text and "2) アキモバ 172,000円" in text and "3) 森森買取 168,000円" in text
    assert "定価 194,800円 より 19,300円 安い" in text
    assert "7日前より -2,500円（下落）" in text


def test_missing_capacity_lists_capacities_and_never_guesses_1tb():
    text = reply("17 pro いくら")
    assert "256GB：最高 175,500円" in text and "512GB：最高 203,500円" in text and "1TB：最高 219,200円" in text
    assert "どの容量か教えて" in text
    assert "ランキング" not in text and "1) ゲストモバイル" not in text


def test_follow_up_uses_the_earlier_phone():
    history = [{"role": "user", "content": "iPhone 17 Pro 256 はいくら？"}, {"role": "assistant", "content": "…"}]
    assert "iPhone 17 Pro 512GB の買取価格" in reply("512 は？", history=history)


def test_comparison():
    text = reply("17 pro 256 と 16e 128 どっちが高い？")
    assert "iPhone 17 Pro 256GB の方が 85,500円 高く売れます" in text


def test_overseas():
    text = reply("17 pro 256 香港ならいくら？")
    assert "香港：HK$9,000（約 180,000円、日本より +4,500円）" in text


def test_sell_timing():
    text = reply("17 pro 256 今売るべき？")
    assert "下がっています" in text
    assert "1週間あたり" in text


def test_bulk_total_and_exclusions():
    text = reply("17 pro 256 x2 と 16e 128 x3 と iPhone 16 x1 合計")
    assert "合計 621,000円（5台）" in text
    assert "iPhone 16 ×1 は容量が分からない／価格がない" in text


def test_unknown_and_unquoted_models():
    assert "iPhone 12 は NOVA の対象外" in reply("iPhone 12 64 いくら")
    assert reply("ビットコインの価格は？") is None


@pytest.mark.parametrize("language,phrase", [("zh", "最高 175,500円"), ("en", "best 175,500円")])
def test_other_languages(language, phrase):
    assert phrase in reply("17 pro 256 いくら", language)


def test_every_amount_in_the_local_answer_is_confirmed():
    for message in ("17 pro 256 いくら", "17 pro いくら", "17 pro 256 と 16e 128 どっちが高い？",
                    "17 pro 256 香港ならいくら？", "17 pro 256 x2 と 16e 128 x3 合計", "17 pro 256 今売るべき？"):
        evidence, intent = ev(message)
        report = verify_answer(answer_from_evidence(evidence, intent, "ja"), evidence, ROWS)
        assert report.status == "ok", (message, report.findings)


def test_helpers():
    assert yen(1234) == "1,234円" and yen(-500, True) == "-500円" and yen(0, True) == "±0円" and yen(None) == "-"
    assert capacity_label("256") == "256GB" and capacity_label("1TB") == "1TB" and capacity_label(None) == ""


US_MARKETS = [{"market": "us", "model": "iPhone 17 Pro", "capacity": "256", "color_code": "silver", "price": 1210,
               "currency": "USD", "offers": 3}]
US_STORES = [
    {"market": "us", "store": "Buyer A", "model": "iPhone 17 Pro", "capacity": "256", "color_code": "silver", "price": 1210, "currency": "USD"},
    {"market": "us", "store": "Buyer A", "model": "iPhone 17 Pro", "capacity": "256", "color_code": "blue", "price": 1180, "currency": "USD"},
    {"market": "us", "store": "Buyer B", "model": "iPhone 17 Pro", "capacity": "256", "color_code": "silver", "price": 1150, "currency": "USD"},
    {"market": "us", "store": "Buyer C", "model": "iPhone 17 Pro", "capacity": "512", "color_code": "silver", "price": 1400, "currency": "USD"},
]


def us_evidence(message):
    understanding = understand(message).to_dict()
    evidence = build_price_evidence(understanding, ROWS, daily_best=DAILY, market_rows=US_MARKETS,
                                    market_store_rows=US_STORES, fx_rates={"USD": {"rate": 150.0}}, today=TODAY)
    return evidence, understanding["intent"]


@pytest.mark.parametrize("language, first, second", [
    ("ja", "1. Buyer A：$1,210（約 181,500円）", "2. Buyer B：$1,150（約 172,500円）"),
    ("zh", "1. Buyer A：$1,210（约 181,500円）", "2. Buyer B：$1,150（约 172,500円）"),
    ("en", "1. Buyer A: $1,210 (about 181,500円)", "2. Buyer B: $1,150 (about 172,500円)"),
])
def test_overseas_lists_the_us_stores(language, first, second):
    evidence, intent = us_evidence("17 pro 256 アメリカならどこが一番高い？")
    text = answer_from_evidence(evidence, intent, language)
    assert first in text and second in text
    assert "Buyer C" not in text  # another capacity


def test_overseas_store_amounts_are_confirmed():
    evidence, intent = us_evidence("17 pro 256 アメリカならいくら？")
    report = verify_answer(answer_from_evidence(evidence, intent, "ja"), evidence, ROWS)
    assert report.status == "ok", report.findings


GLOBAL_MARKETS = [
    {"market": "hk", "model": "iPhone 17 Pro", "capacity": "256", "color_code": "silver", "price": 9500, "currency": "HKD", "offers": 1},
    {"market": "us", "model": "iPhone 17 Pro", "capacity": "256", "color_code": None, "price": 1210, "currency": "USD", "offers": 3},
]
GLOBAL_STORES = [{"market": "us", "store": "Buyer A", "model": "iPhone 17 Pro", "capacity": "256", "color_code": None,
                  "price": 1210, "currency": "USD"}]


def global_evidence(message, markets=GLOBAL_MARKETS):
    understanding = understand(message).to_dict()
    evidence = build_price_evidence(understanding, ROWS, daily_best=DAILY, market_rows=markets,
                                    market_store_rows=GLOBAL_STORES,
                                    fx_rates={"USD": {"rate": 150.0}, "HKD": {"rate": 20.0}}, today=TODAY)
    return evidence, understanding["intent"]


def test_global_ranking_and_small_lead_advice():
    # Japan 175,500 / US $1,210 = 181,500 (+3.4%) / HK HK$9,500 = 190,000 (+8.3%)
    evidence, intent = global_evidence("17 pro 256 世界で一番高く売れるのはどこ？")
    assert intent == "overseas_market"
    text = answer_from_evidence(evidence, intent, "ja")
    assert "【世界比較】iPhone 17 Pro 256GB（円換算・高い順）" in text
    assert "1位 香港 190,000円" in text
    assert "2位 アメリカ 181,500円（Buyer A）／1位より -8,500円" in text
    assert "3位 日本 175,500円（携帯空間）／1位より -14,500円" in text
    assert "おすすめ：香港が 14,500円（+8.3%）高く" in text


def test_small_lead_recommends_japan_and_mentions_the_fall():
    evidence, intent = global_evidence("17 pro 256 アメリカと日本どっちが高い？", markets=GLOBAL_MARKETS[1:])
    text = answer_from_evidence(evidence, intent, "ja")
    assert "アメリカが 6,000円（+3.4%）高いものの" in text and "日本で売るのが現実的です" in text
    assert "日本の価格は下落中なので" in text  # DAILY falls 180,000 -> 175,500


@pytest.mark.parametrize("language, title, advice", [
    ("zh", "【全球比较】iPhone 17 Pro 256GB", "建议：香港高 14,500円（+8.3%）"),
    ("en", "[Global comparison] iPhone 17 Pro 256GB", "Recommendation: Hong Kong pays 14,500円 (+8.3%) more"),
])
def test_global_answer_in_other_languages(language, title, advice):
    evidence, intent = global_evidence("17 pro 256 世界で一番高く売れるのはどこ？")
    text = answer_from_evidence(evidence, intent, language)
    assert title in text and advice in text


def test_japan_best_advice():
    cheap = [{"market": "us", "model": "iPhone 17 Pro", "capacity": "256", "color_code": None, "price": 1000,
              "currency": "USD", "offers": 3}]
    evidence, intent = global_evidence("17 pro 256 アメリカならいくら？", markets=cheap)
    text = answer_from_evidence(evidence, intent, "ja")
    assert "1位 日本 175,500円（携帯空間）" in text and "おすすめ：日本が一番高いので" in text


def test_global_answer_amounts_are_confirmed():
    for markets in (GLOBAL_MARKETS, GLOBAL_MARKETS[1:]):
        for language in ("ja", "zh", "en"):
            evidence, intent = global_evidence("17 pro 256 世界で一番高く売れるのはどこ？", markets=markets)
            report = verify_answer(answer_from_evidence(evidence, intent, language), evidence, ROWS)
            assert report.status == "ok", (language, report.findings)


def color_row(code, ja, zh, en, store, price, exact=True):
    return {"model": "iPhone 17 Pro", "capacity": "256", "color_code": code, "color_name_ja": ja, "color_name_zh": zh,
            "color_name_en": en, "store": store, "price": price, "exact": exact}


COLOR_ROWS = [
    color_row("cosmic-orange", "コズミックオレンジ", "宇宙橙色", "Cosmic Orange", "携帯空間", 175500),
    color_row("silver", "シルバー", "银色", "Silver", "アキモバ", 172000),
    color_row("silver", "シルバー", "银色", "Silver", "森森買取", 168000),
    color_row("silver", "シルバー", "银色", "Silver", "ゲストモバイル", 170000, exact=False),
]


def color_reply(message, language="ja", rows=COLOR_ROWS):
    understanding = understand(message).to_dict()
    evidence = build_price_evidence(understanding, ROWS, daily_best=DAILY, color_rows=rows, today=TODAY)
    return evidence, answer_from_evidence(evidence, understanding["intent"], language)


@pytest.mark.parametrize("language, best, behind", [
    ("ja", "シルバー：最高 172,000円（アキモバ）", "最も高い色（コズミックオレンジ 175,500円）より 3,500円 安くなります。"),
    ("zh", "银色：最高 172,000円（アキモバ）", "比最贵的颜色（宇宙橙色 175,500円）低 3,500円。"),
    ("en", "Silver: best 172,000円 (アキモバ)", "That is 3,500円 less than the top colour (Cosmic Orange 175,500円)."),
])
def test_asked_colour(language, best, behind):
    _evidence, text = color_reply("iPhone 17 Pro 256 シルバー いくら", language)
    assert best in text and behind in text


def test_top_colour_and_shared_store():
    _evidence, text = color_reply("iPhone 17 Pro 256 コズミックオレンジ いくら")
    assert "コズミックオレンジ：最高 175,500円（携帯空間）" in text and "2色の中で一番高い色です。" in text
    shared = [row for row in COLOR_ROWS if row["store"] != "アキモバ"]
    _evidence, text = color_reply("iPhone 17 Pro 256 シルバー いくら", rows=shared)
    assert "シルバー：最高 170,000円（ゲストモバイル）" in text and "※ゲストモバイルは全色同じ価格で買い取ります。" in text


def test_colour_ranking_without_a_colour_and_unquoted_colour():
    _evidence, text = color_reply("iPhone 17 Pro 256 いくら")
    assert "色別の最高値：コズミックオレンジ 175,500円、シルバー 172,000円" in text
    _evidence, text = color_reply("iPhone 17 Pro 256 ディープブルー いくら", rows=COLOR_ROWS[:3])
    assert "の色別の価格は今ありません" in text


def test_colour_answer_amounts_are_confirmed():
    for message in ("iPhone 17 Pro 256 シルバー いくら", "iPhone 17 Pro 256 いくら", "iPhone 17 Pro 256 コズミックオレンジ いくら"):
        for language in ("ja", "zh", "en"):
            evidence, text = color_reply(message, language)
            report = verify_answer(text, evidence, ROWS)
            assert report.status == "ok", (message, language, report.findings)


# --- store against store ---------------------------------------------------

def test_two_stores_side_by_side():
    text = reply("森森買取とアキモバ、17 Pro 256 はどっちが高い？")
    assert "iPhone 17 Pro 256GB：アキモバ、森森買取 の買取価格" in text
    assert "アキモバ：172,000円（3店中2位）" in text and "森森買取：168,000円（3店中3位）" in text
    assert "アキモバ の方が 森森買取 より 4,000円 高く売れます。" in text
    assert "いちばん高いのは 携帯空間 の 175,500円 で、アキモバ より 3,500円 高い" in text
    assert "1) 携帯空間" not in text  # the store answer, not the general ranking


def test_the_best_store_among_the_asked_ones_and_an_unquoted_store():
    text = reply("携帯空間とゲストモバイル 17 pro 256 どっちが高い？")
    assert "携帯空間：175,500円（3店中1位）" in text
    assert "ゲストモバイル：この機種・容量の価格は今ありません。" in text
    assert "携帯空間 は全3店の中で最高値です。" in text


def test_no_asked_store_quotes_the_phone():
    text = reply("ゲストモバイルと買取楽園、17 pro 256 はどっちが高い？")
    assert "ゲストモバイル、買取楽園 はどちらも iPhone 17 Pro 256GB の価格を出していません。" in text


@pytest.mark.parametrize("language, phrase", [
    ("zh", "アキモバ 比 森森買取 多卖 4,000円。"),
    ("en", "アキモバ pays 4,000円 more than 森森買取."),
])
def test_store_comparison_in_other_languages(language, phrase):
    assert phrase in reply("17 pro 256 森森買取和アキモバ哪家收得高", language)


def test_store_comparison_amounts_are_confirmed():
    for message in ("森森買取とアキモバ、17 Pro 256 はどっちが高い？", "which pays more for a 16e 128, 買取楽園 or アキモバ?"):
        evidence, intent = ev(message)
        for language in ("ja", "zh", "en"):
            report = verify_answer(answer_from_evidence(evidence, intent, language), evidence, ROWS)
            assert report.status == "ok", (message, language, report.to_dict())


# --- target price ----------------------------------------------------------

def test_target_reached_lists_the_stores():
    text = reply("17 Pro 256 は17万円以上で売れる？")
    assert "iPhone 17 Pro 256GB は 170,000円 以上で売れるか" in text
    assert "売れます。170,000円 以上の店は 2 店あります。" in text
    assert "1) 携帯空間 175,500円（目標より +5,500円）" in text and "2) アキモバ 172,000円（目標より +2,000円）" in text
    assert "この1週間で 2,500円 下がっています" in text


def test_target_missed_gives_the_gap():
    text = reply("17 Pro 256 は18万円以上で売れる？")
    assert "今のところ 180,000円 に届く店はありません。" in text
    assert "最高は 携帯空間 の 175,500円 で、あと 4,500円 足りません。" in text


def test_target_without_capacity_answers_every_capacity():
    text = reply("17 pro 能卖到18万吗", "zh")
    assert "iPhone 17 Pro 256GB 能不能卖到 180,000円" in text and "还差 4,500円" in text
    assert "iPhone 17 Pro 512GB 能不能卖到 180,000円" in text and "1) 携帯空間 203,500円（比目标 +23,500円）" in text


def test_target_follow_up_in_english():
    history = [{"role": "user", "content": "iPhone 17 Pro 512 はいくら？"}, {"role": "assistant", "content": "…"}]
    text = reply("can I get 200,000 yen for it?", "en", history=history)
    assert "Can iPhone 17 Pro 512GB sell for 200,000円 or more?" in text
    assert "Yes. 1 store(s) pay 200,000円 or more." in text


def test_target_wins_over_a_named_store():
    text = reply("アキモバで 17 Pro 256 は17万円以上で売れる？")
    assert "170,000円 以上の店は 2 店" in text


def test_target_answer_amounts_are_confirmed():
    for message in ("17 Pro 256 は17万円以上で売れる？", "17 Pro 256 は18万円以上で売れる？", "17 pro 能卖到18万吗"):
        evidence, intent = ev(message)
        for language in ("ja", "zh", "en"):
            report = verify_answer(answer_from_evidence(evidence, intent, language), evidence, ROWS)
            assert report.status == "ok", (message, language, report.to_dict())


def test_overseas_answer_lists_the_hong_kong_shops():
    shops = [{"market": "hk", "store": name, "model": "iPhone 17 Pro", "capacity": "256", "color_code": "silver",
              "price": price, "currency": "HKD"} for name, price in (("星輝回收", 8920), ("OK Store", 8840), ("香港", 9000))]
    understanding = understand("香港でどの店が17 Pro 256を一番高く買う？").to_dict()
    evidence = build_price_evidence(understanding, ROWS, daily_best=DAILY, market_rows=MARKETS,
                                    market_store_rows=shops, fx_rates={"HKD": {"rate": 20.0}}, today=TODAY)
    text = answer_from_evidence(evidence, understanding["intent"], "ja")
    assert "1. 星輝回收：HK$8,920（約 178,400円）" in text and "2. OK Store：HK$8,840（約 176,800円）" in text
    assert "香港：HK$9,000" in text and "香港：HK$9,000（星輝回收）" not in text  # the board price is not a shop's
    report = verify_answer(text, evidence, ROWS)
    assert report.status == "ok", report.findings


FALLING = {("iPhone 17 Pro", "256"): [(TODAY - timedelta(days=29 - i), 200000 - 300 * i) for i in range(30)]}


@pytest.mark.parametrize("language, expected", [
    ("ja", "11/19ごろの予測は 189,000円（"),
    ("zh", "预计 11/19 左右为 189,000円（"),
    ("en", "Around 11/19 the best price is expected to be 189,000円 ("),
])
def test_timing_answer_gives_next_weeks_forecast(language, expected):
    understanding = understand("17 pro 256 来週いくらになる？").to_dict()
    evidence = build_price_evidence(understanding, ROWS, daily_best=FALLING, today=TODAY)
    text = answer_from_evidence(evidence, understanding["intent"], language)
    assert expected in text
    assert verify_answer(text, evidence, ROWS).status == "ok"


def test_timing_answer_without_enough_history_says_so():
    understanding = understand("17 pro 256 来週いくらになる？").to_dict()
    evidence = build_price_evidence(understanding, ROWS, daily_best=DAILY, today=TODAY)
    assert "履歴がまだ足りないため、来週の価格は予測していません。" in answer_from_evidence(evidence, understanding["intent"], "ja")
