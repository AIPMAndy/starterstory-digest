#!/usr/bin/env python3
"""Fetch /explore result slices (category / business_type / sort) — each slice
renders 12 public cards with revenue, channels/tools, starting cost and reads."""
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

CATS = ['accessories', 'art', 'baby', 'beauty', 'coaching', 'communication', 'content', 'design',
        'ecommerce', 'education', 'energy', 'entertainment', 'environment', 'events', 'fashion',
        'finance', 'fitness', 'food', 'games', 'gifts', 'hardware', 'health', 'hiring', 'home',
        'hr', 'investing', 'jewelry', 'legal', 'marketing', 'medical', 'movies', 'music', 'news',
        'other', 'outdoor', 'payments', 'pets', 'politics', 'productivity', 'realestate',
        'retail', 'saas', 'sales', 'seo', 'social_media', 'sports', 'technology',
        'transportation', 'travel', 'vice', 'writing']
TYPES = ['ecommerce', 'software', 'publication', 'services']
SORTS = ['', 'earnings_high', 'lowest_initial_investment', 'most_popular', 'most_recent']


def parse_cards(page):
    cards = []
    idxs = [m.start() for m in re.finditer(r'<a class="database-story-result', page)]
    for k, i in enumerate(idxs):
        seg = page[i: idxs[k + 1] if k + 1 < len(idxs) else i + 6000]
        m = re.search(r'href="(/[^"]+)"', seg)
        if not m:
            continue
        path = m.group(1)
        if path.startswith('/data') or path.startswith('/ideas') or path.startswith('/businesses'):
            continue
        slug = path.rstrip('/').rsplit('/', 1)[-1]
        kind = 'story' if path.startswith('/stories/') else 'idea' 
        tg = re.search(r'text-indigo-500">(.*?)</span>', seg)
        ti = re.search(r'text-slate-900 line-clamp-2">(.*?)</div>', seg)
        de = re.search(r'text-slate-500 line-clamp-2">(.*?)</div>', seg)
        spans = re.findall(r'<span[^>]*>([^<]*)</span>', seg[:4000])
        rev = start = reads = None
        tags = []
        title_txt = htmllib.unescape(ti.group(1)).strip() if ti else ""
        for x in spans:
            x = htmllib.unescape(x).strip()
            if not x or x == title_txt:
                continue
            if x.endswith('/mo') and x.startswith('$'):
                rev = x
            elif ' to start' in x:
                start = x
            elif x.endswith('reads'):
                try:
                    reads = int(x.replace('reads', '').replace(',', '').strip())
                except ValueError:
                    pass
            elif '·' not in x and x not in ('Save for later',):
                tags.append(x)
        cards.append({
            "slug": slug,
            "kind": kind,
            "url": "https://www.starterstory.com" + path,
            "meta": htmllib.unescape(tg.group(1)).strip() if tg else "",
            "title": title_txt,
            "desc": htmllib.unescape(de.group(1)).strip() if de else "",
            "revenue": rev, "start_cost": start, "reads": reads,
            "tags": tags,
        })
    return cards


def main():
    slices = []
    for c in CATS:
        for s in SORTS:
            slices.append({k: v for k, v in {"category": c, "sort": s}.items() if v})
    for t in TYPES:
        for s in SORTS:
            slices.append({k: v for k, v in {"business_type": t, "sort": s}.items() if v})
    slices.append({})

    out = os.path.join(HERE, "explore_cards.jsonl")
    donef = os.path.join(HERE, "explore_slices_done.txt")
    done = set(open(donef).read().split()) if os.path.exists(donef) else set()
    conn = http.client.HTTPSConnection("www.starterstory.com", timeout=40)
    for i, sl in enumerate(slices):
        q = ("?" + urlencode(sl)) if sl else ""
        if q in done:
            continue
        try:
            conn.request("GET", "/explore" + q, headers=HEADERS)
            r = conn.getresponse(); b = r.read(); status = r.status
            if r.getheader("Content-Encoding") == "gzip":
                b = gzip.decompress(b)
            page = b.decode("utf-8", "ignore")
        except Exception as e:
            print("ERR", q, repr(e)[:120], flush=True)
            conn = http.client.HTTPSConnection("www.starterstory.com", timeout=40)
            time.sleep(3)
            continue
        if status == 200:
            cards = parse_cards(page)
            with open(out, "a", encoding="utf-8") as f:
                for c in cards:
                    c["_slice"] = q
                    f.write(json.dumps(c, ensure_ascii=False) + "\n")
            with open(donef, "a") as f:
                f.write(q + "\n")
            print(f"[{i+1}/{len(slices)}] {q or '(default)'} cards={len(cards)}", flush=True)
        else:
            print(f"[{i+1}/{len(slices)}] {q} HTTP {status}", flush=True)
            if status == 429:
                time.sleep(45)
        time.sleep(random.uniform(1.0, 1.5))


if __name__ == "__main__":
    main()