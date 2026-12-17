#!/usr/bin/env python3
"""BFS over public /data filter links (business_model / growth / icp / starting_costs).
Each page renders 25 businesses. Persist rows + queue; single thread, gentle pace."""
import gzip
import html as htmllib
import http.client
import json
import os
import random
import re
import time
from urllib.parse import urlencode

HERE = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept": "text/html", "Accept-Encoding": "gzip",
           "Accept-Language": "en-US,en;q=0.9"}

import importlib.util
spec = importlib.util.spec_from_file_location("fd", os.path.join(HERE, "fetch_data_db.py"))
fd = importlib.util.module_from_spec(spec); spec.loader.exec_module(fd)

MAX_PAGES = 800


def main():
    qfile = os.path.join(HERE, "data_queue.txt")
    donefile = os.path.join(HERE, "data_tag_done.txt")
    out = os.path.join(HERE, "data_rows.jsonl")
    seeds = ["", "?sort=earnings_high", "?sort=solopreneur_score_high", "?sort=recently_added",
             "?sort=growth_high", "?sort=lowest_initial_investment", "?sort=most_popular",
             "?starting_costs=low", "?starting_costs=medium", "?starting_costs=high"]
    queue = list(seeds)
    done = set(open(donefile).read().split()) if os.path.exists(donefile) else set()
    if os.path.exists(qfile):
        for line in open(qfile):
            if line.strip() and line.strip() not in queue:
                queue.append(line.strip())
    conn = http.client.HTTPSConnection("www.starterstory.com", timeout=40)
    pages = 0
    i = 0
    while i < len(queue) and pages < MAX_PAGES:
        q = queue[i]; i += 1
        if q in done:
            continue
        try:
            conn.request("GET", "/data" + q, headers=HEADERS)
            r = conn.getresponse(); b = r.read(); status = r.status
            if r.getheader("Content-Encoding") == "gzip":
                b = gzip.decompress(b)
            page = b.decode("utf-8", "ignore")
        except Exception as e:
            print("ERR", q, repr(e)[:120], flush=True)
            conn = http.client.HTTPSConnection("www.starterstory.com", timeout=40)
            time.sleep(3)
            continue
        pages += 1
        if status == 200:
            rows = fd.parse_rows(page)
            with open(out, "a", encoding="utf-8") as f:
                for r_ in rows:
                    r_["_query"] = q
                    f.write(json.dumps(r_, ensure_ascii=False) + "\n")
            with open(donefile, "a") as f:
                f.write(q + "\n")
            done.add(q)
            # collect new filter links
            new = 0
            for h in re.findall(r'href="/data\?([^"]+)"', page):
                h = htmllib.unescape(h)
                if h.startswith(("business_model=", "growth=", "icp=", "starting_costs=", "sort=")) and "&" not in h:
                    qq = "?" + h
                    if qq not in done and qq not in queue[i:]:
                        queue.append(qq); new += 1
            print(f"[{i}/{len(queue)}] {q or '(default)'} rows={len(rows)} newlinks={new} pages={pages}", flush=True)
        else:
            print(f"[{i}/{len(queue)}] {q} HTTP {status}", flush=True)
            if status == 429:
                time.sleep(45)
        time.sleep(random.uniform(0.9, 1.4))
    print("done. pages", pages, "queue", len(queue), flush=True)


if __name__ == "__main__":
    main()