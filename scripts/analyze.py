#!/usr/bin/env python3
"""Turn raw crawl output into the repo's clean datasets + stats.json."""
import csv
import json
import os
import re
import statistics
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)  # repo root when run from repo/scripts

# raw crawl files live next to this script when run from repo/scripts; in dev
# mode they may sit one level up (the working directory).
RAW = next((d for d in (HERE, REPO, os.path.dirname(REPO)) if os.path.exists(os.path.join(d, "data_rows.jsonl"))), HERE)
os.makedirs(os.path.join(REPO, "data"), exist_ok=True)


def load_jsonl(path):
    out = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def parse_money(s):
    """'$100K' -> 100000; '$1.2M' -> 1200000; '$500' -> 500; else None"""
    if not s:
        return None
    m = re.match(r"^\$?([\d.]+)\s*([KMB])?$", s.strip().replace(",", ""))
    if not m:
        return None
    n = float(m.group(1))
    mult = {"K": 1e3, "M": 1e6, "B": 1e9}.get(m.group(2) or "", 1)
    return int(n * mult)


def parse_details(details):
    """Parse the mixed 'facts' column: Founded 2016 / Solo founder / $500 to start / 600K visits/mo / SaaS"""
    out = {"founded_year": None, "team": "", "start_cost_text": "", "start_cost_usd": None,
           "visits_text": "", "visits_monthly": None, "industry_guess": ""}
    if not details:
        return out
    for tok in [t.strip() for t in details.split(" / ") if t.strip()]:
        m = re.match(r"^Founded\s+(\d{4})$", tok)
        if m:
            out["founded_year"] = int(m.group(1)); continue
        if ("founder" in tok.lower()) or tok.endswith("people") or tok == "1 person":
            out["team"] = tok; continue
        m = re.match(r"^(\$[\d.,]+\s*[KMB]?)\s+to start$", tok)
        if m:
            out["start_cost_text"] = m.group(1).replace(" ", "")
            out["start_cost_usd"] = parse_money(out["start_cost_text"]); continue
        m = re.match(r"^([\d.,]+\s*[KMB]?)\s*visits/mo$", tok)
        if m:
            out["visits_text"] = tok
            num = re.match(r"^([\d.]+)\s*([KMB])?", m.group(1))
            if num:
                out["visits_monthly"] = int(float(num.group(1)) * {"K": 1e3, "M": 1e6, "B": 1e9}.get(num.group(2) or "", 1))
            continue
        if not out["industry_guess"] and not re.search(r"\d", tok) and "," not in tok and tok not in ("United States",):
            out["industry_guess"] = tok
    return out


MODEL_ALIASES = {
    "E Commerce": "E-commerce", "Ecommerce": "E-commerce", "E-commerce": "E-commerce",
    "Course": "Digital Products & Courses", "Courses": "Digital Products & Courses",
}


def norm_model(x):
    return MODEL_ALIASES.get(x.strip(), x.strip())


def load_businesses():
    rows = load_jsonl(os.path.join(RAW, "data_rows.jsonl"))
    by = {}
    for r in rows:
        s = r.get("slug")
        if not s:
            continue
        if s not in by:
            by[s] = r
        else:
            # keep the longer tag lists when available
            old = by[s]
            for k in ("model", "growth", "icp"):
                if len(r.get(k, [])) > len(old.get(k, [])):
                    old[k] = r[k]
            if r.get("details") and len(r["details"]) > len(old.get("details", "")):
                old["details"] = r["details"]
    out = []
    for r in by.values():
        d = parse_details(r.get("details", ""))
        rec = {
            "slug": r["slug"], "idea": r.get("idea", ""), "host": r.get("host", ""),
            "description": r.get("description", ""), "url": r.get("url", ""),
            "business_id": r.get("business_id", ""),
            "revenue_text": r.get("revenue_text", ""),
            "revenue_monthly_usd": parse_money(r.get("revenue_text", "")),
            "revenue_source": r.get("revenue_source", ""),
            "models": "; ".join(dict.fromkeys(norm_model(x) for x in r.get("model", []))),
            "growth": "; ".join(dict.fromkeys(r.get("growth", []))),
            "icp": "; ".join(dict.fromkeys(r.get("icp", []))),
            "solo_score": r.get("solo_score"),
            "kind": ("breakdown" if "breakdown" in r["slug"] else
                     "story" if "/stories/" in r.get("url", "") else
                     "business" if "/businesses/" in r.get("url", "") else "idea_page"),
            "facts": r.get("details", ""),
        }
        rec.update({k: (v if v not in (None, "") else "") for k, v in d.items()})
        out.append(rec)
    out.sort(key=lambda x: (-(x["revenue_monthly_usd"] or 0), x["slug"]))
    return out


def pct(a, b):
    return round(a * 100.0 / b, 1) if b else 0


def band(rev):
    if rev is None: return None
    if rev < 1000: return "<$1K"
    if rev < 10000: return "$1K–10K"
    if rev < 50000: return "$10K–50K"
    if rev < 100000: return "$50K–100K"
    if rev < 1000000: return "$100K–1M"
    return "≥$1M"


def top_counter(counter, n=20, total=None):
    return [{"name": k, "count": v, "pct": pct(v, total or sum(counter.values()))}
            for k, v in counter.most_common(n)]


def main():
    biz = load_businesses()
    cards = load_jsonl(os.path.join(RAW, "explore_cards.jsonl"))
    stories = load_jsonl(os.path.join(RAW, "stories_raw.jsonl"))

    # ---- businesses cleanliness: drop obvious junk rows
    biz = [b for b in biz if b["idea"] or b["host"]]

    n = len(biz)
    revs = [b["revenue_monthly_usd"] for b in biz if b["revenue_monthly_usd"]]
    model_c = Counter(); growth_c = Counter(); icp_c = Counter(); ind_c = Counter()
    src_c = Counter(); yr_c = Counter(); team_c = Counter(); cost_c = Counter(); score_band = Counter(); kind_c = Counter()
    for b in biz:
        for x in [y for y in b["models"].split("; ") if y]: model_c[x] += 1
        for x in [y for y in b["growth"].split("; ") if y]: growth_c[x] += 1
        for x in [y for y in b["icp"].split("; ") if y]: icp_c[x] += 1
        if b["industry_guess"]: ind_c[b["industry_guess"]] += 1
        src_c[b["revenue_source"] or "?"] += 1
        kind_c[b["kind"]] += 1
        if b["founded_year"]: yr_c[str(b["founded_year"])] += 1
        t = b["team"]
        if t:
            if "Solo" in t: team_c["Solo founder"] += 1
            elif "co-founder" in t: team_c["2 co-founders"] += 1
            elif t.endswith("people") or t.endswith("person"): team_c["Team (" + t + ")"] += 1
        if isinstance(b["start_cost_usd"], int):
            c = b["start_cost_usd"]
            cost_c["<$100" if c < 100 else "<$1K" if c < 1000 else "$1K–5K" if c < 5000 else "$5K–20K" if c < 20000 else "≥$20K"] += 1
        s = b["solo_score"]
        if isinstance(s, int):
            score_band["80+" if s >= 80 else "60–79" if s >= 60 else "40–59" if s >= 40 else "<40"] += 1

    rev_bands = Counter()
    for r in revs: rev_bands[band(r)] += 1
    order = ["<$1K", "$1K–10K", "$10K–50K", "$50K–100K", "$100K–1M", "≥$1M"]
    scores = sorted(b["solo_score"] for b in biz if isinstance(b["solo_score"], int))

    def q(v, p):
        return v[int(len(v) * p)] if v else None

    # top lists
    top_rev = [{"slug": b["slug"], "idea": b["idea"], "host": b["host"], "revenue": b["revenue_text"],
                "source": b["revenue_source"], "models": b["models"], "growth": b["growth"],
                "solo_score": b["solo_score"], "url": b["url"]}
               for b in sorted(biz, key=lambda x: -(x["revenue_monthly_usd"] or 0))[:30]]
    top_solo = [{"slug": b["slug"], "idea": b["idea"], "host": b["host"], "revenue": b["revenue_text"],
                 "models": b["models"], "growth": b["growth"], "solo_score": b["solo_score"],
                 "url": b["url"]}
                for b in sorted([b for b in biz if isinstance(b["solo_score"], int) and (b["revenue_monthly_usd"] or 0) >= 10000],
                                key=lambda x: (-x["solo_score"], -(x["revenue_monthly_usd"] or 0)))[:30]]

    # explore cards
    card_by = {}
    for c in cards:
        if c["slug"] not in card_by:
            card_by[c["slug"]] = c
        else:
            # merge: prefer record with more fields
            old = card_by[c["slug"]]
            for k in ("revenue", "start_cost", "reads"):
                if old.get(k) is None and c.get(k) is not None:
                    old[k] = c[k]
            if c.get("tags") and len(c["tags"]) > len(old.get("tags", [])):
                old["tags"] = c["tags"]
    cards_u = list(card_by.values())
    reads = [c["reads"] for c in cards_u if c.get("reads")]
    card_tags = Counter()
    card_types = Counter(); card_cats = Counter()
    for c in cards_u:
        for t in c.get("tags", []): card_tags[t] += 1
        if c.get("meta"):
            parts = [p.strip() for p in c["meta"].split(" · ")]
            if len(parts) >= 1: card_types[parts[0]] += 1
            if len(parts) >= 2: card_cats[parts[1]] += 1

    # stories pages
    st_by = {}
    for s in stories:
        st_by.setdefault(s.get("url"), s)
    stories_u = list(st_by.values())
    st_cat = Counter(); st_year = Counter(); st_founders = Counter(); st_country = Counter()
    for s in stories_u:
        st_cat[s.get("category") or "?"] += 1
        if s.get("started"):
            m = re.search(r"(19|20)\d{2}", s["started"])
            if m: st_year[m.group(0)] += 1
        if s.get("founders"):
            st_founders[s["founders"]] += 1
        loc = s.get("location") or ""
        if loc:
            st_country[loc.split(",")[-1].strip()] += 1

    stats = {
        "built_at": "2026-12-17",
        "source": {
            "explore": "https://www.starterstory.com/explore",
            "data": "https://www.starterstory.com/data",
            "sitemap": "https://www.starterstory.com/sitemap",
            "note": "公开页面结构化整理，非 Starter Story 官方发布；数据可能随时间变化。",
        },
        "site_headline": {
            "businesses_listed": 4414, "listing_added_30d": 391, "founder_reported_share": "58%",
            "median_revenue": "$20K/mo", "middle_half": "$4K–$100K/mo",
            "growth_top": {"SEO": "47%", "Word of mouth": "43%", "Email marketing": "34%"},
            "models_top": {"Subscription": "53%", "SaaS": "24%", "E-commerce": "16%"},
        },
        "businesses": {
            "n": n,
            "revenue_known": len(revs),
            "median_revenue_monthly_usd": int(statistics.median(revs)) if revs else None,
            "mean_revenue_monthly_usd": int(sum(revs) / len(revs)) if revs else None,
            "revenue_bands": {k: {"count": rev_bands.get(k, 0), "pct": pct(rev_bands.get(k, 0), len(revs))} for k in order},
            "revenue_source": dict(src_c), "revenue_source_pct": {k: pct(v, n) for k, v in src_c.items()},
            "kinds": dict(kind_c),
            "solo_score": {"n": len(scores), "median": q(scores, .5), "p25": q(scores, .25), "p75": q(scores, .75),
                            "ge80": sum(1 for x in scores if x >= 80)},
            "models": top_counter(model_c, 25, n),
            "growth": top_counter(growth_c, 25, n),
            "icp": top_counter(icp_c, 15, n),
            "industries": top_counter(ind_c, 20, n),
            "founded_years": [{"year": k, "count": v} for k, v in sorted(yr_c.items())],
            "team": top_counter(team_c, 10, sum(team_c.values())),
            "start_cost_bands": top_counter(cost_c, 10, sum(cost_c.values())),
            "solo_score_bands": top_counter(score_band, 10, sum(score_band.values())),
            "top_revenue": top_rev, "top_solo": top_solo,
        },
        "explore_cases": {
            "n": len(cards_u),
            "reads_sum": sum(reads), "reads_median": int(statistics.median(reads)) if reads else None,
            "top_reads": sorted([{"slug": c["slug"], "title": c["title"], "reads": c["reads"],
                                   "revenue": c.get("revenue"), "start_cost": c.get("start_cost"),
                                   "meta": c.get("meta"), "url": c["url"]} for c in cards_u if c.get("reads")],
                                 key=lambda x: -x["reads"])[:30],
            "tags": top_counter(card_tags, 20, len(cards_u)),
            "types": top_counter(card_types, 10, len(cards_u)),
            "categories": top_counter(card_cats, 15, len(cards_u)),
        },
        "stories_detail": {
            "n": len(stories_u),
            "categories": top_counter(st_cat, 20, len(stories_u)),
            "started_years": [{"year": k, "count": v} for k, v in sorted(st_year.items())],
            "founders": top_counter(st_founders, 8, sum(st_founders.values())),
            "countries": top_counter(st_country, 15, sum(st_country.values())),
        },
    }

    # write data files
    os.makedirs(os.path.join(REPO, "data"), exist_ok=True)
    with open(os.path.join(REPO, "data", "businesses.json"), "w", encoding="utf-8") as f:
        json.dump(biz, f, ensure_ascii=False)
    biz_cols = ["slug", "idea", "host", "description", "url", "business_id", "kind", "revenue_text",
                "revenue_monthly_usd", "revenue_source", "models", "growth", "icp", "solo_score",
                "founded_year", "team", "start_cost_text", "start_cost_usd", "visits_text", "visits_monthly",
                "industry_guess", "facts"]
    with open(os.path.join(REPO, "data", "businesses.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=biz_cols, extrasaction="ignore")
        w.writeheader(); w.writerows(biz)

    card_cols = ["slug", "kind", "url", "title", "desc", "meta", "business_type", "category", "location",
                 "revenue", "start_cost", "reads", "tags"]
    with open(os.path.join(REPO, "data", "explore-cases.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(card_cols)
        for c in cards_u:
            meta = c.get("meta", "")
            parts = [p.strip() for p in meta.split(" · ")]
            bt = parts[0] if len(parts) > 0 else ""
            cat = parts[1] if len(parts) > 1 else ""
            loc = " · ".join(parts[2:]) if len(parts) > 2 else ""
            w.writerow([c["slug"], c.get("kind", "story"), c["url"], c["title"], c["desc"], meta, bt, cat, loc,
                        c.get("revenue") or "", c.get("start_cost") or "", c.get("reads") or "",
                        "; ".join(c.get("tags", []))])

    with open(os.path.join(REPO, "data", "explore-cases.json"), "w", encoding="utf-8") as f:
        json.dump(cards_u, f, ensure_ascii=False)

    st_cols = ["slug", "url", "title", "author", "founder_name", "company", "website", "location", "started",
               "category", "revenue_text", "founders", "employees", "published", "modified", "story_id"]
    with open(os.path.join(REPO, "data", "stories-detail.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=st_cols, extrasaction="ignore")
        w.writeheader()
        for s in stories_u:
            w.writerow(s)

    with open(os.path.join(REPO, "data", "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)

    # compact payload for the static site
    site = {"built_at": stats["built_at"], "stats": stats,
            "businesses": [{"s": b["slug"], "i": b["idea"], "h": b["host"], "rv": b["revenue_text"],
                            "rm": b["revenue_monthly_usd"], "rs": b["revenue_source"],
                            "m": b["models"], "g": b["growth"], "c": b["icp"], "sc": b["solo_score"],
                            "fy": b["founded_year"], "tm": b["team"], "cs": b["start_cost_text"],
                            "in": b["industry_guess"], "d": b["description"], "u": b["url"]}
                           for b in biz]}
    with open(os.path.join(REPO, "data", "site-data.json"), "w", encoding="utf-8") as f:
        json.dump(site, f, ensure_ascii=False)

    print("businesses", n, "| rev known", len(revs), "| explore", len(cards_u), "| stories", len(stories_u))
    print("top models", model_c.most_common(8))
    print("top growth", growth_c.most_common(8))


if __name__ == "__main__":
    main()