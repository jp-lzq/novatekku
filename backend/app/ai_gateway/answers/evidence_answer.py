"""Local answers written from the price evidence (no language model needed).

Used when no model is configured or it fails.  Every number comes from
AIRequest.price_evidence, which the gateway builds for the phones recognised in
the question (follow-ups included).  When no capacity was given, every quoted
capacity is listed and the user is asked which one; a capacity is never guessed.
Stores named in the question are compared side by side, and a target price
("20万円以上で売れる？") is answered with the stores that reach it or the gap.
"""

from __future__ import annotations

TEXT = {
    "ja": {
        "store_title": "{model} {capacity}：{stores} の買取価格",
        "store_line": "{store}：{price}（{n}店中{rank}位）",
        "store_unquoted": "{store}：この機種・容量の価格は今ありません。",
        "store_wins": "{winner} の方が {other} より {gap} 高く売れます。",
        "store_tie": "{a} と {b} は同じ {price} です。",
        "store_better_elsewhere": "なお、いちばん高いのは {best} の {price} で、{top} より {gap} 高いです。",
        "store_is_best": "{store} は全{n}店の中で最高値です。",
        "store_none": "{stores} はどちらも {model} {capacity} の価格を出していません。",
        "target_title": "{model} {capacity} は {target} 以上で売れるか",
        "target_yes": "売れます。{target} 以上の店は {n} 店あります。",
        "target_store": "{i}) {store} {price}（目標より +{over}）",
        "target_more": "ほか {n} 店も {target} 以上です。",
        "target_no": "今のところ {target} に届く店はありません。",
        "target_best": "最高は {store} の {price} で、あと {gap} 足りません。",
        "target_down": "この1週間で {change} 下がっています。売るなら早めがおすすめです。",
        "target_up_reached": "この1週間で {change} 上がっています。",
        "target_up_missed": "この1週間で {change} 上がっているので、もう少し様子を見る選択もあります。",
        "target_flat": "この1週間はほぼ横ばいです。",
        "best": "{model} {capacity}：最高 {price}（{store}）",
        "runner_up": "2位 {price}",
        "stores": "{n}店",
        "retail": "定価 {retail} より {diff}",
        "higher": "高い", "lower": "安い",
        "ranking_title": "{model} {capacity} の買取価格（上位）",
        "rank": "{i}) {store} {price}",
        "trend": "7日前より {change}（{direction}）",
        "up": "上昇", "down": "下落", "flat": "横ばい",
        "ask_capacity": "容量が分からなかったので、価格のある容量をすべて出しました。どの容量か教えていただければ店舗別にお答えします。",
        "unknown_model": "{model} は NOVA の対象外の機種です。",
        "no_prices": "{model} は現在、買取価格のデータがありません。",
        "capacity_not_quoted": "{model} {capacity} の価格は今ありません。ほかの容量は次のとおりです。",
        "compare_title": "{a} と {b} の最高買取価格",
        "compare_result": "{winner} の方が {diff} 高く売れます。",
        "compare_same": "どちらも同じ {price} です。",
        "overseas": "{market}：{price}（約 {jpy}、日本より {diff}）",
        "overseas_none": "{model} {capacity} の海外価格は今ありません。",
        "overseas_store": "  {rank}. {store}：{price}（約 {jpy}）",
        "color_title": "{color}の場合",
        "color_best": "{color}：最高 {price}（{store}）",
        "color_shared": "※{store}は全色同じ価格で買い取ります。",
        "color_behind": "最も高い色（{top} {top_price}）より {gap} 安くなります。",
        "color_top": "{n}色の中で一番高い色です。",
        "color_unquoted": "{color}の色別の価格は今ありません。上の価格は色を問わない最高値です。",
        "color_ranking": "色別の最高値：{items}",
        "global_title": "【世界比較】{model} {capacity}（円換算・高い順）",
        "global_rank": "{rank}位 {market} {jpy}{store}{behind}",
        "global_store": "（{store}）", "global_behind": "／1位より -{gap}", "jp": "日本",
        "advice_japan_best": "おすすめ：日本が一番高いので、日本で売るのが最も有利です。",
        "advice_overseas_small": "おすすめ：{market}が {gap}（{pct}）高いものの、送料・手数料・為替でほぼ消える差です。日本で売るのが現実的です。",
        "advice_overseas_clear": "おすすめ：{market}が {gap}（{pct}）高く、現地で売れる方には有利です。送料・手数料・関税・為替の変動を差し引いて判断してください。",
        "advice_japan_only": "おすすめ：比較できる海外価格がないため、日本の価格で判断してください。",
        "advice_falling": "日本の価格は下落中なので、売るなら早めがおすすめです。",
        "advice_rising": "日本の価格は上昇中です。",
        "hk": "香港", "us": "アメリカ",
        "timing_title": "{model} {capacity} の値動き",
        "timing_up": "この1週間は上がっています。急いで売る理由は小さく、もう少し様子を見る選択もあります。",
        "timing_down": "この1週間は下がっています。売るつもりなら早めの方が有利な傾向です。",
        "timing_flat": "この1週間はほぼ横ばいです。価格より、どの店に出すかの方が結果を左右します。",
        "timing_unknown": "値動きを判断できるだけの履歴がまだありません。",
        "slope": "直近30日の傾向は1週間あたり {slope}。",
        "forecast": "{date}ごろの予測は {price}（{low}〜{high}）、今より {change} です。",
        "forecast_insufficient_data": "履歴がまだ足りないため、来週の価格は予測していません。",
        "forecast_no_clear_trend": "値動きにはっきりした傾向がないため、来週の価格は予測していません。",
        "bulk_title": "まとめ売りの合計",
        "bulk_line": "{i}) {model} {capacity} × {qty}：{store} {unit} → {subtotal}",
        "bulk_total": "合計 {total}（{phones}台）",
        "bulk_single": "全部を1店に出すなら {store} が最高で {total}（差 {diff}）。",
        "bulk_excluded": "{model} ×{qty} は容量が分からない／価格がないため合計に含めていません。",
        "retail_title": "{model} {capacity} の Apple 定価は {retail} です。",
        "note": "価格は NOVA が集めた各店の最新の買取価格です。申込前に各店の条件もご確認ください。",
    },
    "zh": {
        "store_title": "{model} {capacity}：{stores} 的回收价",
        "store_line": "{store}：{price}（{n}家里第{rank}）",
        "store_unquoted": "{store}：目前没有这个机型和容量的报价。",
        "store_wins": "{winner} 比 {other} 多卖 {gap}。",
        "store_tie": "{a} 和 {b} 一样，都是 {price}。",
        "store_better_elsewhere": "另外，最高的是 {best} 的 {price}，比 {top} 高 {gap}。",
        "store_is_best": "{store} 是全部{n}家里最高的。",
        "store_none": "{stores} 都没有 {model} {capacity} 的报价。",
        "target_title": "{model} {capacity} 能不能卖到 {target}",
        "target_yes": "能。有 {n} 家店出价在 {target} 以上。",
        "target_store": "{i}) {store} {price}（比目标 +{over}）",
        "target_more": "另外还有 {n} 家也在 {target} 以上。",
        "target_no": "目前没有店能到 {target}。",
        "target_best": "最高的是 {store} 的 {price}，还差 {gap}。",
        "target_down": "最近一周跌了 {change}，要卖的话建议早点卖。",
        "target_up_reached": "最近一周涨了 {change}。",
        "target_up_missed": "最近一周涨了 {change}，不急的话可以再观察一下。",
        "target_flat": "最近一周基本持平。",
        "best": "{model} {capacity}：最高 {price}（{store}）",
        "runner_up": "第2 {price}",
        "stores": "{n}家店",
        "retail": "比官网价 {retail} {diff}",
        "higher": "高", "lower": "低",
        "ranking_title": "{model} {capacity} 回收价（前几名）",
        "rank": "{i}) {store} {price}",
        "trend": "比7天前 {change}（{direction}）",
        "up": "上涨", "down": "下跌", "flat": "持平",
        "ask_capacity": "你没说容量，所以把有报价的容量都列出来了。告诉我是哪个容量，我再给你各店价格。",
        "unknown_model": "{model} 不在 NOVA 的收录范围内。",
        "no_prices": "{model} 目前没有回收价数据。",
        "capacity_not_quoted": "{model} {capacity} 目前没有报价，其他容量如下。",
        "compare_title": "{a} 和 {b} 的最高回收价",
        "compare_result": "{winner} 能多卖 {diff}。",
        "compare_same": "两者一样，都是 {price}。",
        "overseas": "{market}：{price}（约 {jpy}，比日本 {diff}）",
        "overseas_none": "{model} {capacity} 目前没有海外价格。",
        "overseas_store": "  {rank}. {store}：{price}（约 {jpy}）",
        "color_title": "{color}的话",
        "color_best": "{color}：最高 {price}（{store}）",
        "color_shared": "※{store}所有颜色同价回收。",
        "color_behind": "比最贵的颜色（{top} {top_price}）低 {gap}。",
        "color_top": "是{n}种颜色里最贵的。",
        "color_unquoted": "{color}目前没有分颜色报价，上面是不分颜色的最高价。",
        "color_ranking": "各颜色最高价：{items}",
        "global_title": "【全球比较】{model} {capacity}（换算日元，从高到低）",
        "global_rank": "第{rank} {market} {jpy}{store}{behind}",
        "global_store": "（{store}）", "global_behind": "／比第1 -{gap}", "jp": "日本",
        "advice_japan_best": "建议：日本最高，在日本卖最划算。",
        "advice_overseas_small": "建议：{market}高 {gap}（{pct}），但这点差价基本会被运费、手续费和汇率吃掉，在日本卖更实际。",
        "advice_overseas_clear": "建议：{market}高 {gap}（{pct}），人在当地能卖的话更划算；请扣掉运费、手续费、关税和汇率波动再决定。",
        "advice_japan_only": "建议：没有可比较的海外价格，按日本价格判断。",
        "advice_falling": "日本价格在下跌，要卖的话建议早点卖。",
        "advice_rising": "日本价格在上涨。",
        "hk": "香港", "us": "美国",
        "timing_title": "{model} {capacity} 的价格走势",
        "timing_up": "最近一周在上涨，不急着卖的话可以再观察一下。",
        "timing_down": "最近一周在下跌，打算卖的话早点卖通常更有利。",
        "timing_flat": "最近一周基本持平，选哪家店比等时机更影响结果。",
        "timing_unknown": "历史数据还不够，暂时判断不了走势。",
        "slope": "近30天的趋势是每周 {slope}。",
        "forecast": "预计 {date} 左右为 {price}（{low}~{high}），比现在 {change}。",
        "forecast_insufficient_data": "历史数据还不够，暂不预测下周价格。",
        "forecast_no_clear_trend": "价格没有明显趋势，暂不预测下周价格。",
        "bulk_title": "批量合计",
        "bulk_line": "{i}) {model} {capacity} × {qty}：{store} {unit} → {subtotal}",
        "bulk_total": "合计 {total}（{phones}台）",
        "bulk_single": "全部卖给一家的话，{store} 最高，{total}（差 {diff}）。",
        "bulk_excluded": "{model} ×{qty} 因为不知道容量或没有报价，没有算进合计。",
        "retail_title": "{model} {capacity} 的苹果官网价是 {retail}。",
        "note": "价格是 NOVA 汇总的各店最新回收价，提交前请再确认各店的条件。",
    },
    "en": {
        "store_title": "{model} {capacity}: buyback prices at {stores}",
        "store_line": "{store}: {price} (#{rank} of {n} stores)",
        "store_unquoted": "{store}: no price for this model and capacity right now.",
        "store_wins": "{winner} pays {gap} more than {other}.",
        "store_tie": "{a} and {b} pay the same, {price}.",
        "store_better_elsewhere": "The best price overall is {best} at {price}, {gap} more than {top}.",
        "store_is_best": "{store} pays the most of all {n} stores.",
        "store_none": "None of {stores} quotes {model} {capacity}.",
        "target_title": "Can {model} {capacity} sell for {target} or more?",
        "target_yes": "Yes. {n} store(s) pay {target} or more.",
        "target_store": "{i}) {store} {price} (+{over} over the target)",
        "target_more": "{n} more store(s) also pay {target} or more.",
        "target_no": "No store pays {target} right now.",
        "target_best": "The best is {store} at {price}, {gap} short.",
        "target_down": "Prices fell {change} over the past week; if you plan to sell, sooner is better.",
        "target_up_reached": "Prices rose {change} over the past week.",
        "target_up_missed": "Prices rose {change} over the past week, so waiting a little is an option.",
        "target_flat": "Prices were flat over the past week.",
        "best": "{model} {capacity}: best {price} ({store})",
        "runner_up": "2nd {price}",
        "stores": "{n} stores",
        "retail": "{diff} than the Apple price {retail}",
        "higher": "higher", "lower": "lower",
        "ranking_title": "{model} {capacity} buyback prices (top stores)",
        "rank": "{i}) {store} {price}",
        "trend": "{change} vs 7 days ago ({direction})",
        "up": "rising", "down": "falling", "flat": "flat",
        "ask_capacity": "No capacity was given, so every quoted capacity is listed. Tell me which one and I will show the prices by store.",
        "unknown_model": "{model} is not a model NOVA covers.",
        "no_prices": "There is no buyback price for {model} right now.",
        "capacity_not_quoted": "There is no price for {model} {capacity} right now. Other capacities:",
        "compare_title": "Best buyback price: {a} vs {b}",
        "compare_result": "{winner} sells for {diff} more.",
        "compare_same": "Both are {price}.",
        "overseas": "{market}: {price} (about {jpy}, {diff} vs Japan)",
        "overseas_none": "No overseas price for {model} {capacity} right now.",
        "overseas_store": "  {rank}. {store}: {price} (about {jpy})",
        "color_title": "For {color}",
        "color_best": "{color}: best {price} ({store})",
        "color_shared": "Note: {store} pays the same for every colour.",
        "color_behind": "That is {gap} less than the top colour ({top} {top_price}).",
        "color_top": "It is the highest-paying of {n} colours.",
        "color_unquoted": "There is no colour-specific price for {color} right now; the price above is the best for any colour.",
        "color_ranking": "Best price by colour: {items}",
        "global_title": "[Global comparison] {model} {capacity} (in yen, highest first)",
        "global_rank": "#{rank} {market} {jpy}{store}{behind}",
        "global_store": " ({store})", "global_behind": " / {gap} below #1", "jp": "Japan",
        "advice_japan_best": "Recommendation: Japan pays the most, so selling in Japan is the best choice.",
        "advice_overseas_small": "Recommendation: {market} pays {gap} ({pct}) more, but shipping, fees and the exchange rate mostly eat that gap. Selling in Japan is the practical choice.",
        "advice_overseas_clear": "Recommendation: {market} pays {gap} ({pct}) more, which helps if you can sell there. Subtract shipping, fees, customs and exchange-rate moves before deciding.",
        "advice_japan_only": "Recommendation: there is no comparable overseas price, so judge by the Japanese price.",
        "advice_falling": "Japanese prices are falling, so if you plan to sell, sooner is better.",
        "advice_rising": "Japanese prices are rising.",
        "hk": "Hong Kong", "us": "United States",
        "timing_title": "{model} {capacity} price trend",
        "timing_up": "Prices rose over the past week; if you are not in a hurry, waiting a little is reasonable.",
        "timing_down": "Prices fell over the past week; if you plan to sell, sooner tends to be better.",
        "timing_flat": "Prices were flat over the past week; which store you choose matters more than timing.",
        "timing_unknown": "There is not enough history yet to judge the trend.",
        "slope": "The 30-day trend is {slope} per week.",
        "forecast": "Around {date} the best price is expected to be {price} ({low}-{high}), {change} from now.",
        "forecast_insufficient_data": "There is not enough history yet to forecast next week's price.",
        "forecast_no_clear_trend": "Prices show no clear trend, so next week's price is not forecast.",
        "bulk_title": "Total for the set",
        "bulk_line": "{i}) {model} {capacity} × {qty}: {store} {unit} → {subtotal}",
        "bulk_total": "Total {total} ({phones} phones)",
        "bulk_single": "Selling everything to one store: {store} pays the most, {total} ({diff}).",
        "bulk_excluded": "{model} ×{qty} is not in the total (capacity unknown or no price).",
        "retail_title": "The Apple price of {model} {capacity} is {retail}.",
        "note": "Prices are the latest buyback quotes NOVA collected. Please check each store's conditions before applying.",
    },
}


def yen(value: int | None, signed: bool = False) -> str:
    if value is None:
        return "-"
    if signed:
        sign = "+" if value > 0 else "-" if value < 0 else "±"
        return f"{sign}{abs(int(value)):,}円"
    return f"{int(value):,}円"


def money(value: int, currency: str) -> str:
    return {"HKD": "HK$", "USD": "$"}.get(currency, "") + f"{int(value):,}" + ("円" if currency == "JPY" else "")


def capacity_label(capacity: str | None) -> str:
    if not capacity:
        return ""
    return f"{capacity}GB" if str(capacity).isdigit() else str(capacity)


def _t(language: str) -> dict:
    return TEXT.get(language, TEXT["en"])


def _priced(item: dict) -> list[dict]:
    return [entry for entry in item.get("capacities") or [] if (entry.get("quotes") or {}).get("best_price")]


def _notes(item: dict, t: dict) -> list[str]:
    notes = item.get("notes") or []
    if "unknown_model" in notes:
        return [t["unknown_model"].format(model=item["model"])]
    if "no_prices" in notes:
        return [t["no_prices"].format(model=item["model"])]
    if "capacity_not_quoted" in notes:
        return [t["capacity_not_quoted"].format(model=item["model"], capacity=capacity_label(item.get("requested_capacity")))]
    return []


def summary_line(model: str, entry: dict, t: dict) -> str:
    quotes = entry["quotes"]
    parts = [t["best"].format(model=model, capacity=capacity_label(entry["capacity"]), price=yen(quotes["best_price"]),
                              store=quotes["best_store"])]
    if quotes.get("runner_up_price"):
        parts.append(t["runner_up"].format(price=yen(quotes["runner_up_price"])))
    parts.append(t["stores"].format(n=quotes["store_count"]))
    if quotes.get("best_vs_retail") is not None and quotes.get("retail_price"):
        diff = quotes["best_vs_retail"]
        parts.append(t["retail"].format(retail=yen(quotes["retail_price"]),
                                        diff=f"{yen(abs(diff))} {t['higher'] if diff >= 0 else t['lower']}"))
    trend = entry.get("trend") or {}
    if trend.get("change_7d"):
        parts.append(t["trend"].format(change=yen(trend["change_7d"]["change"], True),
                                       direction=t.get(trend.get("direction"), "")))
    return " / ".join(parts)


def _color_name(names: dict | None, code: str | None, language: str) -> str:
    return (names or {}).get(language if language in ("ja", "zh", "en") else "en") or code or ""


def color_lines(entry: dict, t: dict, language: str) -> list[str]:
    """The asked colour (its best price, where, and the gap to the top colour), or every colour when none was asked."""
    colors = entry.get("colors") or {}
    requested = colors.get("requested")
    if requested:
        name = _color_name(requested.get("names"), requested["code"], language)
        if not requested.get("quoted"):
            return [t["color_unquoted"].format(color=name)]
        lines = [t["color_best"].format(color=name, price=yen(requested["best_price"]), store=requested["best_store"])]
        if requested.get("source") == "all_colors":
            lines.append(t["color_shared"].format(store=requested["best_store"]))
        if requested.get("behind_top"):
            top_code = requested.get("top_color")
            top = next((color for color in colors.get("colors") or [] if color["code"] == top_code), {})
            lines.append(t["color_behind"].format(top=_color_name(requested.get("top_color_names"), top_code, language),
                                                  top_price=yen(top.get("best_price")), gap=yen(requested["behind_top"])))
        elif requested.get("rank") == 1 and requested.get("color_count", 0) > 1:
            lines.append(t["color_top"].format(n=requested["color_count"]))
        return lines
    if colors.get("color_spread"):
        items = [f"{_color_name(color['names'], color['code'], language)} {yen(color['best_price'])}"
                 for color in colors["colors"][:6]]
        return [t["color_ranking"].format(items="、".join(items) if language in ("ja", "zh") else ", ".join(items))]
    return []


def price_answer(evidence: dict, language: str) -> str:
    t = _t(language)
    lines: list[str] = []
    ask = False
    for item in evidence.get("items") or []:
        lines += _notes(item, t)
        priced = _priced(item)
        if len(priced) == 1 and item.get("requested_capacity"):
            entry = priced[0]
            lines.append(t["ranking_title"].format(model=item["model"], capacity=capacity_label(entry["capacity"])))
            for i, rank in enumerate((entry["quotes"].get("ranking") or [])[:3], start=1):
                lines.append(t["rank"].format(i=i, store=rank["store"], price=yen(rank["price"])))
            lines.append(summary_line(item["model"], entry, t))
            lines += color_lines(entry, t, language)
        else:
            lines += [summary_line(item["model"], entry, t) for entry in priced]
            ask = ask or (len(priced) > 1 and "capacity_missing" in (item.get("notes") or []))
    if ask:
        lines.append(t["ask_capacity"])
    return "\n".join(lines)


def compare_answer(evidence: dict, language: str) -> str:
    t = _t(language)
    items = [item for item in evidence.get("items") or [] if _priced(item)]
    if len(items) < 2:
        return price_answer(evidence, language)
    lines = [t["compare_title"].format(a=items[0]["model"], b=items[1]["model"])]
    for item in items:
        lines += [summary_line(item["model"], entry, t) for entry in _priced(item)]
    firsts = [(item["model"], _priced(item)[0]) for item in items[:2]]
    same_capacity = firsts[0][1]["capacity"] == firsts[1][1]["capacity"] or len(_priced(items[0])) == len(_priced(items[1])) == 1
    if same_capacity:
        (model_a, a), (model_b, b) = firsts
        pa, pb = a["quotes"]["best_price"], b["quotes"]["best_price"]
        if pa == pb:
            lines.append(t["compare_same"].format(price=yen(pa)))
        else:
            winner = f"{model_a} {capacity_label(a['capacity'])}" if pa > pb else f"{model_b} {capacity_label(b['capacity'])}"
            lines.append(t["compare_result"].format(winner=winner, diff=yen(abs(pa - pb))))
    return "\n".join(lines)


def _percent(value: float | None) -> str:
    return "" if value is None else f"{value:+.1f}%"


def global_lines(model: str, entry: dict, t: dict) -> list[str]:
    """Every market ranked in yen, then where to sell (the comparison comes from the gateway's evidence)."""
    comparison = entry.get("global")
    if not comparison or len(comparison.get("ranking") or []) < 2:
        return []
    lines = [t["global_title"].format(model=model, capacity=capacity_label(entry["capacity"]))]
    for market in comparison["ranking"]:
        lines.append(t["global_rank"].format(
            rank=market["rank"], market=t.get(market["market"], market["market"]), jpy=yen(market["price_jpy"]),
            store=t["global_store"].format(store=market["store"]) if market.get("store") else "",
            behind=t["global_behind"].format(gap=yen(market["behind_top"])) if market.get("behind_top") else ""))
    best_abroad = comparison.get("best_overseas_market")
    advice = t[f"advice_{comparison['advice']}"].format(
        market=t.get(best_abroad, best_abroad or ""), gap=yen(comparison.get("overseas_gap")),
        pct=_percent(comparison.get("overseas_gap_percent")))
    lines.append(advice)
    direction = comparison.get("japan_direction")
    if direction == "down" and comparison["advice"] != "overseas_clear":
        lines.append(t["advice_falling"])
    elif direction == "up":
        lines.append(t["advice_rising"])
    return lines


def overseas_answer(evidence: dict, language: str) -> str:
    t = _t(language)
    lines: list[str] = []
    for item in evidence.get("items") or []:
        lines += _notes(item, t)
        for entry in _priced(item):
            lines.append(summary_line(item["model"], entry, t))
            markets = entry.get("overseas") or []
            if not markets:
                lines.append(t["overseas_none"].format(model=item["model"], capacity=capacity_label(entry["capacity"])))
            for market in markets:
                if market.get("price_jpy") is None:
                    continue
                lines.append(t["overseas"].format(market=t.get(market["market"], market["market"]),
                                                  price=money(market["price"], market["currency"]),
                                                  jpy=yen(market["price_jpy"]), diff=yen(market.get("vs_japan"), True)))
                for rank, store in enumerate(market.get("stores") or [], start=1):
                    if store.get("price_jpy") is None:
                        continue
                    lines.append(t["overseas_store"].format(rank=rank, store=store["store"],
                                                            price=money(store["price"], store["currency"]),
                                                            jpy=yen(store["price_jpy"])))
            lines += global_lines(item["model"], entry, t)
    return "\n".join(lines)


def forecast_lines(entry: dict, t: dict) -> list[str]:
    """Next week's price with its range, or why there is no forecast."""
    forecast = entry.get("forecast") or {}
    status = forecast.get("status")
    if status == "ok":
        return [t["forecast"].format(date=forecast["target_date"][5:].replace("-", "/"), price=yen(forecast["predicted"]),
                                     low=yen(forecast["low"]), high=yen(forecast["high"]),
                                     change=yen(forecast["change"], True))]
    if status in ("insufficient_data", "no_clear_trend"):
        return [t[f"forecast_{status}"]]
    return []


def timing_answer(evidence: dict, language: str) -> str:
    t = _t(language)
    lines: list[str] = []
    for item in evidence.get("items") or []:
        lines += _notes(item, t)
        for entry in _priced(item)[:3]:
            trend = entry.get("trend") or {}
            lines.append(t["timing_title"].format(model=item["model"], capacity=capacity_label(entry["capacity"])))
            lines.append(summary_line(item["model"], entry, t))
            lines.append(t.get(f"timing_{trend.get('direction', 'unknown')}", t["timing_unknown"]))
            if trend.get("slope_per_week") is not None:
                lines.append(t["slope"].format(slope=yen(trend["slope_per_week"], True)))
            lines += forecast_lines(entry, t)
    return "\n".join(lines)


def bulk_answer(evidence: dict, language: str) -> str:
    t = _t(language)
    bulk = evidence.get("bulk") or {}
    lines = [t["bulk_title"]]
    for i, line in enumerate(bulk.get("lines") or [], start=1):
        lines.append(t["bulk_line"].format(i=i, model=line["model"], capacity=capacity_label(line["capacity"]),
                                           qty=line["quantity"], store=line["store"], unit=yen(line["unit_price"]),
                                           subtotal=yen(line["subtotal"])))
    lines.append(t["bulk_total"].format(total=yen(bulk.get("total")), phones=bulk.get("phones")))
    single = bulk.get("single_store")
    if single:
        lines.append(t["bulk_single"].format(store=single["store"], total=yen(single["total"]),
                                             diff=yen(single["difference"], True)))
    for item in bulk.get("excluded") or []:
        lines.append(t["bulk_excluded"].format(model=item["model"], qty=item["quantity"]))
    return "\n".join(lines)


def retail_answer(evidence: dict, language: str) -> str:
    t = _t(language)
    lines = []
    for item in evidence.get("items") or []:
        for entry in _priced(item):
            retail = (entry.get("quotes") or {}).get("retail_price")
            if retail:
                lines.append(t["retail_title"].format(model=item["model"], capacity=capacity_label(entry["capacity"]),
                                                      retail=yen(retail)))
    return "\n".join(lines) or price_answer(evidence, language)


def _join(names: list[str], language: str) -> str:
    return ("、" if language in ("ja", "zh") else ", ").join(names)


def store_compare_answer(evidence: dict, language: str) -> str:
    """The stores named in the question side by side: prices, places and which one pays more."""
    t = _t(language)
    comparison = evidence.get("store_compare") or {}
    lines: list[str] = []
    for item in evidence.get("items") or []:
        lines += _notes(item, t)
    for item in comparison.get("items") or []:
        model, capacity = item["model"], capacity_label(item["capacity"])
        stores = item.get("stores") or []
        asked = [store["store"] for store in stores] + list(item.get("unquoted") or [])
        if lines:
            lines.append("")
        lines.append(t["store_title"].format(model=model, capacity=capacity, stores=_join(asked, language)))
        if not stores:
            lines.append(t["store_none"].format(stores=_join(asked, language), model=model, capacity=capacity))
            continue
        for store in stores:
            lines.append(t["store_line"].format(store=store["store"], price=yen(store["price"]), rank=store["rank"],
                                                n=item["store_count"]))
        lines += [t["store_unquoted"].format(store=store) for store in item.get("unquoted") or []]
        if item.get("winner"):
            lines.append(t["store_wins"].format(winner=item["winner"], other=stores[1]["store"], gap=yen(item["gap"])))
        elif item.get("tie"):
            lines.append(t["store_tie"].format(a=stores[0]["store"], b=stores[1]["store"], price=yen(stores[0]["price"])))
        if item.get("gap_to_best"):
            lines.append(t["store_better_elsewhere"].format(best=item["best_store"], price=yen(item["best_price"]),
                                                            top=stores[0]["store"], gap=yen(item["gap_to_best"])))
        elif item.get("store_count", 0) > 1:
            lines.append(t["store_is_best"].format(store=stores[0]["store"], n=item["store_count"]))
    return "\n".join(lines) if comparison.get("items") else price_answer(evidence, language)


def _target_trend(item: dict, t: dict) -> str | None:
    change, direction = item.get("change_7d"), item.get("direction")
    if direction == "flat":
        return t["target_flat"]
    if change is None or direction not in ("up", "down"):
        return None
    if direction == "down":
        return t["target_down"].format(change=yen(abs(change)))
    key = "target_up_reached" if item["reached"] else "target_up_missed"
    return t[key].format(change=yen(abs(change)))


def target_answer(evidence: dict, language: str) -> str:
    """Whether the price the user hopes for is reached, by which stores, or how far short the best price is."""
    t = _t(language)
    assessment = evidence.get("target_price") or {}
    if not assessment.get("items"):
        return price_answer(evidence, language)
    lines: list[str] = []
    for item in evidence.get("items") or []:
        lines += _notes(item, t)
    for item in assessment["items"]:
        target = yen(item["target"])
        if lines:
            lines.append("")
        lines.append(t["target_title"].format(model=item["model"], capacity=capacity_label(item["capacity"]), target=target))
        if item["reached"]:
            lines.append(t["target_yes"].format(target=target, n=item["reached_count"]))
            for i, store in enumerate(item["stores"], start=1):
                lines.append(t["target_store"].format(i=i, store=store["store"], price=yen(store["price"]),
                                                      over=yen(store["over_target"])))
            if item["reached_count"] > len(item["stores"]):
                lines.append(t["target_more"].format(n=item["reached_count"] - len(item["stores"]), target=target))
        else:
            lines.append(t["target_no"].format(target=target))
            lines.append(t["target_best"].format(store=item["best_store"], price=yen(item["best_price"]),
                                                 gap=yen(item["shortfall"])))
        trend = _target_trend(item, t)
        if trend:
            lines.append(trend)
    return "\n".join(lines)


ANSWERS = {
    "price_quote": price_answer,
    "store_ranking": price_answer,
    "model_compare": compare_answer,
    "overseas_market": overseas_answer,
    "sell_timing": timing_answer,
    "retail_price": retail_answer,
    "target_price": target_answer,
}


def answer_from_evidence(evidence: dict, intent: str | None, language: str) -> str | None:
    """A complete local answer, or None when the evidence has nothing to say."""
    if not evidence or not evidence.get("items"):
        return None
    if evidence.get("bulk") and (evidence["bulk"].get("lines")):
        body = bulk_answer(evidence, language)
    elif (evidence.get("store_compare") or {}).get("items") and intent != "target_price":
        # "森森買取とアキモバはどっち？": the named stores, whatever the wording made the intent
        body = store_compare_answer(evidence, language)
    else:
        body = ANSWERS.get(intent or "", price_answer)(evidence, language)
    if not body.strip():
        return None
    if evidence.get("has_prices"):
        body += "\n\n" + _t(language)["note"]
    return body
