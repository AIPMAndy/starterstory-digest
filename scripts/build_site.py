#!/usr/bin/env python3
"""Build the public page, reading guide and cover from the same data snapshot."""
import json
import re
from collections import Counter
from html import unescape
from pathlib import Path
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


def render(template, values):
    """Substitute each marker once, without rewriting embedded user data."""
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: str(values[m[1]]), template)


def questions(template):
    # The accessible FAQ text and the structured answers share one source.
    section = template.split('<section id="faq">', 1)[1].split('</section>', 1)[0]
    pairs = re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", section, re.S)
    if not pairs or len(pairs) != section.count("<details"):
        raise ValueError("Unexpected FAQ structure")
    def plain(value):
        return unescape(re.sub(r"<[^>]+>", "", value)).strip()
    return [{"@type": "Question", "name": plain(q),
             "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in pairs]


def main():
    stats = json.load(open(os.path.join(REPO, "data", "stats.json"), encoding="utf-8"))
    site = json.load(open(os.path.join(REPO, "data", "site-data.json"), encoding="utf-8"))
    b = stats["businesses"]
    e = stats["explore_cases"]
    sd = stats["stories_detail"]

    n = b["n"]
    root = Path(REPO)
    scripts = Path(HERE)
    rows = json.loads((root / "data/businesses.json").read_text(encoding="utf-8"))
    date = stats["built_at"]
    listed = stats["site_headline"]["businesses_listed"]
    if (not rows or len(rows) != n or len(site["businesses"]) != n or
            site["built_at"] != date or site["stats"] != stats):
        raise ValueError("Inconsistent snapshot. Rebuild all data files together.")
    by_source = Counter()
    for row in rows:
        score = row.get("solo_score")
        source = row.get("revenue_source")
        if type(score) is not int or not 0 <= score <= 100 or source not in ("Reported", "Estimated"):
            raise ValueError("Cannot verify solo_score or revenue_source")
        if score >= 80:
            by_source[source] += 1
    total = sum(by_source.values())
    if total != b["solo_score"]["ge80"]:
        raise ValueError("The score breakdown disagrees with stats.json")
    title = f"Starter Story 生意拆解库｜{num(n)} 条公开样本与获客渠道"
    desc = f"从 {num(n)} 条 Starter Story 公开样本中按商业模式和获客渠道筛选，再按单人适配度排序。可下载 CSV、JSON 并复核统计口径。非官方整理，收入来自自报或估算。"
    scope = f"{date} 的中文数据库快照包含 {num(n)} 条公开样本。同日原平台页头列出 {num(listed)} 个生意。本站筛选和图表按 {num(n)} 条计算，样本来自公开页面，无法代表整个平台。"
    example = f"单人适配度达到 80 分的有 {num(total)} 条。其中 {num(by_source['Reported'])} 条收入标为创始人自报（Reported），{num(by_source['Estimated'])} 条标为平台估算（Estimated）。两种收入都未经独立核实。"
    task = {
        "page": SITE + "#sample-scope", "read_only": True,
        "input": {"snapshot": date, "solo_score_min": 80},
        "expected": {"rows": n, "matched": total, "Reported": by_source["Reported"],
                     "Estimated": by_source["Estimated"]},
        "sources": [SITE + path for path in ("data/businesses.json", "data/stats.json",
                                              "docs/02-data-map.md", "docs/03-what-the-data-says.md")],
    }
    fields = {
        "DATE": date, "COUNT": num(n), "LISTED": num(listed), "SCOPE": scope, "EXAMPLE": example,
        "MEDIAN": num(b["median_revenue_monthly_usd"]), "SCORE": b["solo_score"]["median"],
        "EXPLORE": num(e["n"]), "STORIES": num(sd["n"]), "MATCHED": num(total),
        "TASK_JSON": json.dumps(task, ensure_ascii=False, indent=2),
    }
    guide = render((scripts / "llms_template.txt").read_text(encoding="utf-8"), fields)
    cover = render((scripts / "cover_template.svg").read_text(encoding="utf-8"), fields)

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
    ins.append(f'<p class="note">以上图表采用本站 {num(n)} 条公开样本。原平台在快照日列出的 {num(listed)} 个生意另见'
               '<a href="data/stats.json">汇总文件</a>中的 site_headline。</p>')
    insights_html = "".join(ins)

    tpl = (scripts / "site_template.html").read_text(encoding="utf-8")
    tpl = tpl.replace("$N$", num(n)).replace("{{BUILT_AT}}", date).replace("{{LISTED}}", num(listed))
    # ---- JSON-LD
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": SITE + "#website", "name": "Starter Story 生意拆解库",
             "url": SITE, "inLanguage": "zh-CN",
             "description": desc,
             "author": {"@type": "Person", "name": "AI酋长Andy (AIPMAndy)", "url": "https://metaver.vip/"}},
            {"@type": "Dataset", "@id": SITE + "#dataset", "name": "Starter Story Digest 生意数据集",
             "description": scope,
             "url": SITE, "license": "https://creativecommons.org/licenses/by/4.0/",
             "creator": {"@type": "Person", "name": "AI酋长Andy (AIPMAndy)", "url": "https://metaver.vip/"},
             "isBasedOn": ["https://www.starterstory.com/explore", "https://www.starterstory.com/data"],
             "dateModified": stats["built_at"],
             "variableMeasured": ["月收入", "商业模式", "获客渠道", "启动成本", "solo 评分", "成立年份", "员工规模"],
             "distribution": [
                 {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "data/businesses.csv"},
                 {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "data/businesses.json"}]},
            {"@type": "FAQPage", "@id": SITE + "#faq", "mainEntity": questions(tpl)},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "生意数据库", "item": SITE + "#database"}]}
        ]
    }
    jsonld = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")

    data_json = json.dumps(site, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    fields.update(TITLE=esc(title), DESC=esc(desc), CANONICAL=SITE, COVER=SITE + "assets/cover.svg",
                  JSONLD=jsonld, STAT_CARDS=stat_html, INSIGHTS_HTML=insights_html, DATA_JSON=data_json)
    page = render(tpl, fields)
    for path, content in (("index.html", page), ("llms.txt", guide), ("assets/cover.svg", cover)):
        (root / path).write_text(content, encoding="utf-8")
        print("wrote", path, len(content.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()
