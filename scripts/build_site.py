#!/usr/bin/env python3
"""Generate index.html from data/stats.json + data/site-data.json + the template."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SITE = "https://aipmandy.github.io/starterstory-digest/"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def num(n):
    return f"{n:,}" if isinstance(n, int) else str(n)


def bar_rows(items, total, top=8):
    out = []
    mx = max([i["count"] for i in items[:top]] or [1])
    for it in items[:top]:
        w = round(it["count"] * 100 / mx, 1)
        out.append(f'<div class="bar-row"><span>{esc(it["name"])}</span>'
                   f'<div class="bar-track"><div class="bar-fill" style="width:{w}%"></div></div>'
                   f'<span class="bar-num">{it["pct"]}%</span></div>')
    return "".join(out)


def main():
    stats = json.load(open(os.path.join(REPO, "data", "stats.json"), encoding="utf-8"))
    site = json.load(open(os.path.join(REPO, "data", "site-data.json"), encoding="utf-8"))
    b = stats["businesses"]
    e = stats["explore_cases"]
    sd = stats["stories_detail"]

    n = b["n"]
    # ---- stat cards
    cards = [
        (num(n), "已收录的生意（公开样本）"),
        (b.get("median_revenue_text") or (f"${b['median_revenue_monthly_usd']:,}/mo" if b.get("median_revenue_monthly_usd") else "—"), "样本中位月收入"),
        (f"{b['solo_score']['ge80']:,}", "solo 评分 ≥ 80 的生意"),
        (num(e["n"]), "Explore 案例卡片"),
    ]
    stat_html = "".join(f'<div class="stat"><b>{esc(a)}</b><span>{esc(c)}</span></div>' for a, c in cards)

    # ---- insights
    ins = []
    ins.append('<div class="bars">')
    ins.append('<div><h3>商业模式 Top 8（可见标签计数）</h3>' + bar_rows(b["models"], n) + "</div>")
    ins.append('<div><h3>获客渠道 Top 8</h3>' + bar_rows(b["growth"], n) + "</div>")
    ins.append('<div><h3>月收入区间分布</h3>' + "".join(
        f'<div class="bar-row"><span>{esc(k)}</span><div class="bar-track"><div class="bar-fill" style="width:{v["pct"]}%"></div></div><span class="bar-num">{v["pct"]}%</span></div>'
        for k, v in b["revenue_bands"].items()) + "</div>")
    ins.append('<div><h3>成立年份分布（有年份的样本）</h3>' + bar_rows(
        sorted([{"name": y["year"], "count": y["count"],
                 "pct": round(y["count"] * 100 / max(1, sum(x["count"] for x in b["founded_years"])), 1)}
                for y in b["founded_years"]], key=lambda x: -x["count"])[:8], n) + "</div>")
    ins.append("</div>")
    ins.append('<p class="note">注：以上为本仓库抓到的公开样本分布（N=' + num(n) + '），并非全站统计；Starter Story 官方页头口径为：4,414 个生意、中位月收入 $20K、SEO 47% / 口碑 43% / 邮件 34%、订阅 53% / SaaS 24% / 电商 16%。</p>')
    insights_html = "".join(ins)

    # ---- JSON-LD
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": SITE + "#website", "name": "Starter Story 生意拆解库",
             "url": SITE, "inLanguage": "zh-CN",
             "description": "把 Starter Story 公开的 4,000+ 个真实生意整理成可搜索的开源中文数据库：月收入、商业模式、获客渠道、启动成本与 solo 评分。",
             "author": {"@type": "Person", "name": "AI酋长Andy (AIPMAndy)", "url": "https://metaver.vip/"}},
            {"@type": "Dataset", "@id": SITE + "#dataset", "name": "Starter Story Digest 生意数据集",
             "description": "抓取自 starterstory.com/data 与 starterstory.com/explore 公开页面的结构化生意数据（收入、模式、增长渠道、启动成本、solo 评分），附 8 篇中文方法论。",
             "url": SITE, "license": "https://creativecommons.org/licenses/by/4.0/",
             "creator": {"@type": "Person", "name": "AI酋长Andy (AIPMAndy)", "url": "https://metaver.vip/"},
             "isBasedOn": ["https://www.starterstory.com/explore", "https://www.starterstory.com/data"],
             "dateModified": stats["built_at"],
             "variableMeasured": ["月收入", "商业模式", "获客渠道", "启动成本", "solo 评分", "成立年份", "员工规模"],
             "distribution": [
                 {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "data/businesses.csv"},
                 {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "data/businesses.json"}]},
            {"@type": "FAQPage", "@id": SITE + "#faq", "mainEntity": [
                {"@type": "Question", "name": "这个仓库是什么？", "acceptedAnswer": {"@type": "Answer", "text": "一份对 starterstory.com/explore 与 starterstory.com/data 公开内容的开源中文消化：结构化数据（CSV/JSON）+ 方法论文档 + 可交互的静态网页。不是 Starter Story 官方项目。"}},
                {"@type": "Question", "name": "数据从哪里来，靠谱吗？", "acceptedAnswer": {"@type": "Answer", "text": "2026-12-17 抓取自 Starter Story 公开页面与 sitemap。收入数字是创始人自报（Reported）或平台估算（Estimated），未经独立核实；样本为公开页面可见部分，非随机抽样。"}},
                {"@type": "Question", "name": "可以拿去做商业项目吗？", "acceptedAnswer": {"@type": "Answer", "text": "数据是事实性信息，整理与代码以 MIT / CC BY 4.0 开源，请保留来源链接与署名。Starter Story 原文章受版权保护，本仓库不收录原文正文。"}},
                {"@type": "Question", "name": "我能复制这些生意吗？", "acceptedAnswer": {"@type": "Answer", "text": "不能。数据只能帮你缩小范围、看清结构和渠道，不能替代自己的验证。请读 06 选题筛选与 07 三十天验证。"}}
            ]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "生意数据库", "item": SITE + "#database"}]}
        ]
    }
    jsonld = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")

    data_json = json.dumps(site, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    title = "Starter Story 生意拆解库：4,400+ 真实生意的收入、模式与获客（开源）"
    desc = ("把 Starter Story 公开的 4,000+ 个真实生意整理成开源中文数据库：月收入、商业模式、获客渠道、启动成本、solo 评分，"
            "可搜索可筛选；附选题评分表与 30 天验证计划。非官方，收入数字为自报或估算。")

    tpl = open(os.path.join(HERE, "site_template.html"), encoding="utf-8").read()
    tpl = (tpl.replace("{{TITLE}}", title).replace("{{DESC}}", esc(desc))
           .replace("{{CANONICAL}}", SITE)
           .replace("{{COVER}}", SITE + "assets/cover.svg")
           .replace("{{JSONLD}}", jsonld)
           .replace("{{BUILT_AT}}", stats["built_at"])
           .replace("{{STAT_CARDS}}", stat_html)
           .replace("{{INSIGHTS_HTML}}", insights_html)
           .replace("{{DATA_JSON}}", data_json)
           .replace("$N$", num(n)))
    with open(os.path.join(REPO, "index.html"), "w", encoding="utf-8") as f:
        f.write(tpl)
    print("wrote index.html", len(tpl), "bytes")


if __name__ == "__main__":
    main()