#!/usr/bin/env python3
"""Structure + SEO/GEO self-check for the starterstory-digest repo."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
errs = []
ok = []


def check(cond, msg):
    (ok if cond else errs).append(msg)


def main():
    # required files
    for f in ["README.md", "README.en.md", "LICENSE", "LICENSE-CONTENT.md", "llms.txt",
              "robots.txt", "sitemap.xml", "index.html", "data/businesses.csv",
              "data/businesses.json", "data/explore-cases.csv", "data/stories-detail.csv",
              "data/stats.json", "data/site-data.json",
              "docs/01-what-is-starter-story.md", "docs/02-data-map.md", "docs/03-what-the-data-says.md",
              "docs/04-business-models.md", "docs/05-growth-channels.md", "docs/06-idea-selection.md",
              "docs/07-30-day-validation.md", "docs/08-case-teardowns.md",
              "templates/case-breakdown-card.md", "templates/idea-scorecard.csv",
              "templates/30-day-validation.csv"]:
        check(os.path.exists(os.path.join(REPO, f)), f"exists: {f}")

    html = open(os.path.join(REPO, "index.html"), encoding="utf-8").read()

    # title
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    title = m.group(1) if m else ""
    check(30 <= len(title) <= 75, f"title length {len(title)} (30–75): {title}")
    # description
    m = re.search(r'<meta name="description" content="([^"]*)"', html)
    desc = m.group(1) if m else ""
    check(70 <= len(desc) <= 160, f"meta description length {len(desc)} (70–160)")
    # h1
    h1s = re.findall(r"<h1[ >]", html)
    check(len(h1s) == 1, f"exactly one h1 (got {len(h1s)})")
    # lang / viewport / canonical
    check('lang="zh-CN"' in html, 'html lang="zh-CN"')
    check('name="viewport"' in html, "viewport meta")
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    check(bool(m) and m.group(1) == "https://aipmandy.github.io/starterstory-digest/", "self canonical")
    # og
    for p in ["og:title", "og:description", "og:url", "og:image", "og:type"]:
        check(f'property="{p}"' in html, f"meta {p}")
    check('name="twitter:card"' in html, "twitter card")
    # json-ld parses
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    check(len(blocks) >= 1, "json-ld present")
    ld = None
    if blocks:
        try:
            ld = json.loads(blocks[0])
            ok.append("json-ld parses")
        except Exception as e:
            errs.append(f"json-ld parse: {e}")
    if ld:
        txt = json.dumps(ld, ensure_ascii=False)
        for k in ["WebSite", "Dataset", "FAQPage", "BreadcrumbList"]:
            check(f'"{k}"' in txt, f"json-ld has {k}")
    # images alt
    imgs = re.findall(r"<img\b[^>]*>", html)
    check(all('alt=' in i for i in imgs), f"all {len(imgs)} imgs have alt")
    # data embedded
    m = re.search(r'<script id="ss-data" type="application/json">(.*?)</script>', html, re.S)
    check(bool(m), "embedded ss-data JSON")
    if m:
        try:
            d = json.loads(m.group(1).replace("<\\/", "</"))
            check(len(d.get("businesses", [])) > 100, f"embedded businesses: {len(d.get('businesses', []))}")
        except Exception as e:
            errs.append(f"ss-data parse: {e}")
    # stats
    st = json.load(open(os.path.join(REPO, "data", "stats.json"), encoding="utf-8"))
    check(st["businesses"]["n"] > 500, f"businesses n={st['businesses']['n']}")
    # docs links in index exist
    for href in re.findall(r'href="https://github\.com/AIPMAndy/starterstory-digest/blob/main/([^"#]+)"', html):
        check(os.path.exists(os.path.join(REPO, href)), f"doc link exists: {href}")
    # llms / robots
    check("Sitemap:" in open(os.path.join(REPO, "robots.txt")).read(), "robots has sitemap")
    check("aipmandy.github.io/starterstory-digest" in open(os.path.join(REPO, "sitemap.xml")).read(), "sitemap urls")
    check(os.path.getsize(os.path.join(REPO, "llms.txt")) > 200, "llms.txt non-trivial")

    guide = open(os.path.join(REPO, "llms.txt"), encoding="utf-8").read()
    example = json.loads(re.search(r"~~~json\s*(.*?)\s*~~~", guide, re.S)[1])
    rows = json.load(open(os.path.join(REPO, "data", "businesses.json"), encoding="utf-8"))
    selected = [r for r in rows if r["solo_score"] >= 80]
    check(example["read_only"] and example["input"] == {"snapshot": st["built_at"], "solo_score_min": 80},
          "guide uses current snapshot")
    check(example["expected"] == {"rows": len(rows), "matched": len(selected),
          **{k: sum(r["revenue_source"] == k for r in selected) for k in ("Reported", "Estimated")}},
          "reproduce guide example")
    check(f'{len(rows):,}' in title and 'id="sample-scope"' in html and 'href="llms.txt"' in html,
          "sample size and reading path in HTML")
    check(not re.search(r"\{\{[A-Z_]+\}\}", guide + html), "resolved template markers")
    if ld:
        dataset = next(x for x in ld["@graph"] if x["@type"] == "Dataset")
        check(dataset["description"] in html.split("</head>")[-1] and dataset["description"] in guide,
              "sample scope matches the visible page and reading guide")

    print(f"OK {len(ok)} checks, {len(errs)} errors")
    for e in errs:
        print("  [ERR]", e)
    if errs:
        sys.exit(1)


if __name__ == "__main__":
    main()