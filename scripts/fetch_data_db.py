#!/usr/bin/env python3
"""Fetch Starter Story /data (Idea Database, beta) listing pages and keep the
publicly rendered rows. Single thread, gentle pacing, no retries."""
import gzip
import html as htmllib
import http.client
import json
import os
import random
import re
import sys
import time
from urllib.parse import urlencode

HERE = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept": "text/html", "Accept-Encoding": "gzip",
           "Accept-Language": "en-US,en;q=0.9"}


def fetch(conn, path):
    conn.request("GET", path, headers=HEADERS)
    r = conn.getresponse()
    b = r.read()
    if r.getheader("Content-Encoding") == "gzip":
        b = gzip.decompress(b)
    return r.status, b.decode("utf-8", "ignore")


def txt(x):
    return htmllib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip()


def parse_rows(page):
    rows = []
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", m.group(1), re.S)
        if len(tds) < 8:
            continue
        td = tds
        am = re.search(r'<a class="nostylelink"[^>]*title="([^"]*)"[^>]*href="([^"]+)"', td[0])
        if not am:
            am = re.search(r'<a[^>]*href="([^"]+)"[^>]*class="nostylelink"[^>]*>', td[0])
            if not am:
                continue
            href = am.group(1); idea = ""
        else:
            idea = htmllib.unescape(am.group(1)); href = am.group(2)
        if not href.startswith("/"):
            continue
        slug = href.rstrip("/").rsplit("/", 1)[-1]
        _path = href
        host = re.search(r'class="db-ident-host">([^<]*)<', td[0])
        d = re.search(r'class="db-ident-sub"[^>]*title="([^"]*)"', td[0])
        bid = re.search(r"businessId:\s*(\d+)", td[0])
        rev = re.search(r'<span class="db-rev-fig">\s*([^<]*?)\s*<small>', td[1])
        revsrc = re.search(r'<span class="db-rev-src">([^<]*)<', td[1])
        est = "is-estimated" in td[1]
        model = re.findall(r'class="db-tag-label">([^<]*)<', td[2])
        mm = re.search(r'class="db-tag-more">\+(\d+)<', td[2])
        growth = re.findall(r'class="db-tag-label">([^<]*)<', td[3])
        gm = re.search(r'class="db-tag-more">\+(\d+)<', td[3])
        icp = re.findall(r'class="db-tag-label">([^<]*)<', td[4])
        im = re.search(r'class="db-tag-more">\+(\d+)<', td[4])
        facts = re.findall(r"<span>([^<]+)</span>", td[6])
        score = re.search(r'class="db-score-num">(\d+)<', td[7])
        rows.append({
            "slug": slug,
            "url": "https://www.starterstory.com" + _path,
            "idea": idea,
            "host": htmllib.unescape(host.group(1)).strip() if host else "",
            "description": htmllib.unescape(d.group(1)).strip() if d else "",
            "business_id": bid.group(1) if bid else "",
            "revenue_text": rev.group(1).strip() if rev else "",
            "revenue_source": (revsrc.group(1).strip() if revsrc else ("Estimated" if est else "Self-reported")),
            "model": [htmllib.unescape(x).strip() for x in model],
            "model_more": int(mm.group(1)) if mm else 0,
            "growth": [htmllib.unescape(x).strip() for x in growth],
            "growth_more": int(gm.group(1)) if gm else 0,
            "icp": [htmllib.unescape(x).strip() for x in icp],
            "icp_more": int(im.group(1)) if im else 0,
            "details": htmllib.unescape(" / ".join(facts)).strip(),
            "solo_score": int(score.group(1)) if score else None,
        })
    return rows


def main():
    combos = []
    sorts = ["", "solopreneur_score_high", "recently_added", "earnings_high",
             "growth_high", "lowest_initial_investment", "most_popular"]
    for s in sorts:
        for rev in ["all", "low", "medium", "high"]:
            for sc in ["all", "low", "medium", "high"]:
                p = {"sort": s, "revenue": rev, "starting_costs": sc}
                p = {k: v for k, v in p.items() if v}
                combos.append("?" + urlencode(p) if p else "")
    # de-dup and drop the bare all/all/all combo except one
    combos = list(dict.fromkeys(combos))

    out_path = os.path.join(HERE, "data_rows.jsonl")
    seen_path = os.path.join(HERE, "data_done.txt")
    done = set(open(seen_path).read().split()) if os.path.exists(seen_path) else set()
    conn = http.client.HTTPSConnection("www.starterstory.com", timeout=40)
    for i, q in enumerate(combos):
        if q in done:
            continue
        try:
            status, page = fetch(conn, "/data" + q)
        except Exception as e:
            print("ERR", q, repr(e)[:100], flush=True)
            conn = http.client.HTTPSConnection("www.starterstory.com", timeout=40)
            time.sleep(3)
            continue
        if status == 200:
            rows = parse_rows(page)
            with open(out_path, "a", encoding="utf-8") as f:
                for r in rows:
                    r["_query"] = q
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            with open(seen_path, "a") as f:
                f.write(q + "\n")
            print(f"[{i+1}/{len(combos)}] {q or '(default)'} -> {len(rows)} rows", flush=True)
        else:
            print(f"[{i+1}/{len(combos)}] {q} -> HTTP {status}", flush=True)
            if status == 429:
                time.sleep(45)
        time.sleep(random.uniform(0.8, 1.3))


if __name__ == "__main__":
    main()