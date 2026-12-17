"""Local answers used when no language model is configured or it fails."""

from datetime import datetime

from app.ai_gateway.core import AIRequest
from app.ai_gateway.answers.evidence_answer import answer_from_evidence


def format_jpy(value: int) -> str:
    return f"{value:,}円"


def build_bulk_total_reply(bulk_quote: dict | None, language: str) -> str | None:
    if not bulk_quote:
        return None

    rows = bulk_quote["rows"]
    grand_total = bulk_quote["total"]

    if language == "ja":
        line_items = [
            f"{idx}) {row['product']} / {row['store']} / 単価 {format_jpy(row['unit_price'])} × {row['quantity']} = {format_jpy(row['subtotal'])}"
            for idx, row in enumerate(rows, start=1)
        ]
        note_a = f"今回の合計は上位価格ベースで {format_jpy(grand_total)} です。機種ごとに一番高い店舗を採用しているため、実際に同時出品する前に在庫状況や受付条件の再確認は必要です。"
        note_b = f"もし一括でまとめて売るなら、機種ごとに最適店舗が分かれる可能性があります。高額帯は店ごとの差が広がりやすいので、まとめ売りと分割売却のどちらが有利かも比べる価値があります。"
        return f"1. 合計金額の内訳\n" + "\n".join(line_items) + f"\n合計 = {format_jpy(grand_total)}\n\n2. AIコメント\n{note_a}\n\n3. AIコメント\n{note_b}"

    if language == "zh":
        line_items = [
            f"{idx}) {row['product']} / {row['store']} / 单价 {format_jpy(row['unit_price'])} × {row['quantity']} = {format_jpy(row['subtotal'])}"
            for idx, row in enumerate(rows, start=1)
        ]
        note_a = f"这次合计按当前可见最高报价计算是 {format_jpy(grand_total)}。我这里是按每个机型分别取最高价店铺来算的，所以真正同时出货前，最好再确认一次各店当下是否还收、以及数量限制。"
        note_b = f"如果你准备一批一起卖，要注意最优店铺未必是同一家。高价机型通常店铺差更大，所以“全部给一家”未必比“分开给最高价店”更划算，这个差额值得你再比一次。"
        return f"1. 合计金额明细\n" + "\n".join(line_items) + f"\n合计 = {format_jpy(grand_total)}\n\n2. AI自动内容\n{note_a}\n\n3. AI自动内容\n{note_b}"

    line_items = [
        f"{idx}) {row['product']} / {row['store']} / unit {format_jpy(row['unit_price'])} × {row['quantity']} = {format_jpy(row['subtotal'])}"
        for idx, row in enumerate(rows, start=1)
    ]
    note_a = f"The current visible best-price total is {format_jpy(grand_total)}. This uses the top store for each model separately, so you should still re-check availability and quantity acceptance before selling."
    note_b = f"If you plan to sell the batch together, the best store may differ by model. Premium devices often have wider store spreads, so splitting the batch by best buyer can outperform sending everything to one shop."
    return f"1. Total breakdown\n" + "\n".join(line_items) + f"\nTotal = {format_jpy(grand_total)}\n\n2. AI comment\n{note_a}\n\n3. AI comment\n{note_b}"


def summarize_catalog(catalog: list[dict], language: str) -> str:
    preview = []
    for row in catalog[:12]:
        capacities = row.get("capacities") or []
        if capacities:
            preview.append(f"{row['model']}（{' / '.join(capacities)}）")
        else:
            preview.append(row["model"])

    if language == "ja":
        return "現在データ上で確認できる主な iPhone は、" + "、".join(preview) + " です。気になるモデルがあれば、容量まで指定すると店舗別価格をそのまま出せます。"
    if language == "zh":
        return "当前数据里能识别的主要 iPhone 型号有：" + "、".join(preview) + "。如果你把机型和容量一起告诉我，我可以直接给你各店价格。"
    return "The main iPhone models currently visible in the data are: " + ", ".join(preview) + ". If you specify model and storage, I can return store-by-store pricing."


def build_market_line(item: dict, language: str) -> str:
    market_average = item.get("market_average")
    market_median = item.get("market_median")
    market_store_count = item.get("market_store_count")
    market_confidence = item.get("market_confidence")
    if not market_average:
        return ""

    average_text = format_jpy(int(market_average))
    median_text = format_jpy(int(market_median or market_average))
    count_text = str(market_store_count or "-")
    confidence_text = str(market_confidence or "-")

    if language == "ja":
        return f"\n市場平均 {average_text} / 中央値 {median_text} / 採用店舗 {count_text} / 信頼度 {confidence_text}"
    if language == "zh":
        return f"\n市场均价 {average_text} / 中位价 {median_text} / 采用店铺 {count_text} / 可信度 {confidence_text}"
    return f"\nMarket average {average_text} / median {median_text} / stores {count_text} / confidence {confidence_text}"


def select_ai_note(message: str, product_name: str, store_name: str, spread: int, language: str, note_group: str) -> str:
    seed_text = f"{message}|{product_name}|{store_name}|{spread}|{datetime.utcnow().isoformat(timespec='microseconds')}"
    seed = sum(ord(ch) for ch in f"{seed_text}|{note_group}")

    if language == "ja":
        notes = (
            [
                f"今日の相場感では、{store_name}が価格面でかなり強く見えます。{product_name}は単価が高い分だけ店舗差も広がりやすく、上位店を押さえるだけで結果が変わりやすい局面です。相場が大きく崩れている感じではないので、条件が合えば早めに動いても不自然ではありません。",
                f"NOVA AI の見立てでは、{product_name}は比較の価値が高い機種です。特に今はトップ帯の店がかなり前に出ており、同じ日に申し込んでも店選びで受取額に差が出やすい状態です。価格だけでなく申込条件も一緒に見ながら決めるのが効率的です。",
                f"今回の価格分布を見ると、{product_name}はまだ高値を維持しています。ただし高値圏のときほど店舗ごとの査定ポリシー差が表面化しやすく、上位店に絞って見比べる意味があります。価格更新が細かい店なら、短時間でも数字が動く可能性はあります。",
            ]
            if note_group == "group_a"
            else [
                f"売却判断としては悪くないタイミングです。{product_name}は上位と下位の差がはっきりしているため、どこに出すかで手残りの印象が変わります。価格だけで即決するより、URL先の条件や減額ルールまで軽く見てから決める方がブレが少なくなります。",
                f"今の見え方なら、{store_name}を軸に比較するのが素直です。{product_name}は需要が残っている一方で、店側の在庫状況によって提示額が揺れやすいタイプでもあります。今日中に結論を出すなら、上位3店だけに絞って確認する進め方で十分です。",
                f"NOVA AI では、今回の{product_name}は『価格差を取りにいく価値がある機種』と見ています。トップ店に寄せていく動きが見える一方、下位店との差も残っているため、単純に近い店へ出すより価格優先で選ぶ方が納得しやすい相場です。",
            ]
        )
        return notes[seed % len(notes)]

    if language == "zh":
        notes = (
            [
                f"从这一轮报价看，{store_name} 在价格端明显更强，说明当前高价回收单正在向头部店铺集中。{product_name} 这种高单价机型，店与店之间的差距通常不会太小，只看一家很容易错过更高价。现在的盘面还不算弱，愿意出手的话不必拖太久。",
                f"NOVA AI 的判断是，{product_name} 目前属于很值得先比价再行动的机型。前几家店的报价已经拉开层次，同一天提交给不同店铺，最终回收金额可能就会出现明显差别。先锁定前 3 家，再看各自条件，会比盲目出手更稳。",
                f"这批数据说明 {product_name} 还在高位区间运行，但高位并不代表所有店都愿意给同样的价。越是这种阶段，头部店和普通店的差别越容易被放大。你如果今天准备卖，优先围绕高价店做比较会更划算。",
            ]
            if note_group == "group_a"
            else [
                f"如果从操作角度看，现在并不是差的卖出窗口。{product_name} 的上位报价仍然有支撑，但后排店铺跟价并不整齐，所以选店比单纯等待更重要。与其把时间放在猜涨跌，不如直接盯住前三家店铺的实际报价和结算条件。",
                f"按当前分布，{store_name} 可以作为第一观察对象，但不建议只看一家。{product_name} 这种机型的回收逻辑，往往是价格、到货判定和减额规则一起决定结果。先把高价店的链接逐个看一遍，通常比反复搜索更有效率。",
                f"NOVA AI 更倾向把这次行情理解成“价格差已足够明显”的阶段。也就是说，你现在真正该抓的不是极限顶部，而是把明显高于平均值的店铺先筛出来。对 {product_name} 来说，这样做比广撒网更容易拿到理想结果。",
            ]
        )
        return notes[seed % len(notes)]

    notes = (
        [
            f"On the current snapshot, {store_name} is clearly leading on price, which usually means top buyers are still willing to compete for this tier. With {product_name}, the store gap is wide enough that checking only one shop would leave money on the table. The market tone is not weak right now, so moving sooner is still a reasonable call.",
            f"NOVA AI would treat {product_name} as a model where comparison matters more than waiting. The top stores are already separating from the rest, and that means the selling outcome can change materially depending on where you apply. Narrowing down to the top three stores is the most efficient move here.",
            f"The current spread suggests {product_name} is still holding a strong resale zone, but not every store is pricing it the same way. In this kind of setup, the upside usually comes from choosing the right buyer rather than chasing a perfect market top. The pricing picture still supports active selling.",
        ]
        if note_group == "group_a"
        else [
            f"From an execution angle, this is still a workable selling window. What stands out is not just the top quote, but how unevenly the rest of the market is following it. For {product_name}, that usually means store selection has more impact than short-term waiting. Checking the top links carefully is the practical move.",
            f"{store_name} can be your anchor quote, but it should not be the only one you look at. Premium-device buyback outcomes often come down to pricing plus condition rules plus intake policy. For {product_name}, comparing just the top three stores can already improve the odds of landing the better result.",
            f"NOVA AI reads this setup as a phase where visible pricing dispersion is already large enough to act on. Instead of trying to predict the exact top, the better play is to isolate the clearly stronger buyers first. That approach tends to work well for {product_name} in the current market snapshot.",
        ]
    )
    return notes[seed % len(notes)]


def build_local_ai_reply(request: AIRequest) -> str:
    message = request.message
    full_price_data = request.price_rows
    filtered_price_data = request.matched_rows
    language = request.message_language

    if not full_price_data:
        if language == "ja":
            return "現在は参照できる価格データがまだありません。少し時間をおいてからもう一度お試しください。"
        if language == "zh":
            return "当前还没有可用的价格数据，稍后再试。"
        return "No price data is available yet. Please try again shortly."

    # The evidence knows which phone (and capacity) was asked about, including follow-ups,
    # and never guesses a capacity.  The older paths below remain for questions it cannot cover.
    understanding = getattr(request, "understanding", None) or {}
    evidence_reply = answer_from_evidence(getattr(request, "price_evidence", None) or {}, understanding.get("intent"), language)
    if evidence_reply:
        return evidence_reply

    bulk_reply = build_bulk_total_reply(request.bulk_quote, language)
    if bulk_reply:
        return bulk_reply

    if request.catalog_question:
        return summarize_catalog(request.catalog, language)

    if not filtered_price_data or filtered_price_data == full_price_data:
        if language == "ja":
            return "いま AI 側の詳細解析が使えないため、機種名と容量をもう少し具体的に入力してください。例えば「iPhone 17 Pro 256GB」や「17 Pro Max 256GB × 6」のように書いていただければ、再度案内しやすくなります。"
        if language == "zh":
            return "当前 AI 详细解析暂时不可用，请把机型和容量写得更具体一点，比如“iPhone 17 Pro 256GB”或“17 Pro Max 256GB * 6”，这样我更容易继续给你结果。"
        return "The full AI analysis is temporarily unavailable. Please specify the model and storage more clearly, for example `iPhone 17 Pro 256GB` or `17 Pro Max 256GB * 6`."

    ranked = sorted(filtered_price_data, key=lambda item: item.get("price") or 0, reverse=True)
    top = ranked[0]
    top_price = int(top.get("price") or 0)
    product_name = top.get("product") or top.get("model") or "iPhone"
    store_name = top.get("store") or "不明"
    spread = top_price - int((ranked[-1].get("price") or top_price))
    top3 = ranked[:3]
    market_line = build_market_line(top, language)
    note_a = select_ai_note(message, product_name, store_name, spread, language, "group_a")
    note_b = select_ai_note(message, product_name, store_name, spread, language, "group_b")

    if language == "ja":
        price_lines = []
        for index, item in enumerate(top3, start=1):
            url = item.get("store_url")
            suffix = f" / {url}" if url else ""
            profit = int(item.get("profit") or 0)
            price_lines.append(f"{index}) {item.get('store')} 価格 {format_jpy(int(item.get('price') or 0))} / 利益 {format_jpy(profit)}{suffix}")
        return (
            f"1. 価格と利益の高い店舗（{product_name}）\n" + "\n".join(price_lines) +
            f"{market_line}\n\n2. AIコメント\n{note_a}\n\n3. AIコメント\n{note_b}"
        )

    if language == "zh":
        price_lines = []
        for index, item in enumerate(top3, start=1):
            url = item.get("store_url")
            suffix = f" / {url}" if url else ""
            profit = int(item.get("profit") or 0)
            price_lines.append(f"{index}) {item.get('store')} 价格 {format_jpy(int(item.get('price') or 0))} / 利润 {format_jpy(profit)}{suffix}")
        return (
            f"1. 价钱店铺（{product_name}）\n" + "\n".join(price_lines) +
            f"{market_line}\n\n2. AI自动内容\n{note_a}\n\n3. AI自动内容\n{note_b}"
        )

    price_lines = []
    for index, item in enumerate(top3, start=1):
        url = item.get("store_url")
        suffix = f" / {url}" if url else ""
        profit = int(item.get("profit") or 0)
        price_lines.append(f"{index}) {item.get('store')} price {format_jpy(int(item.get('price') or 0))} / profit {format_jpy(profit)}{suffix}")
    return (
        f"1. Prices and profit by store ({product_name})\n" + "\n".join(price_lines) +
        f"{market_line}\n\n2. AI comment\n{note_a}\n\n3. AI comment\n{note_b}"
    )
