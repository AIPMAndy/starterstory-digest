#!/usr/bin/env python3
"""Scrape public Starter Story story-page metadata (no login).

One request per story page, polite pacing, no retries: failures are logged
to errors.jsonl and skipped.
"""
import gzip
import html as htmllib
import http.client
import json
import os
import random
import re
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Encoding": "gzip",
    "Accept-Language": "en-US,en;q=0.9",
}

_lock = threading.Lock()
_done = 0
_total = 0


def fetch(conn, url):
    path = url.split("starterstory.com", 1)[1]
    conn.request("GET", path, headers=HEADERS)
    resp = conn.getresponse()
    body = resp.read()
    if resp.getheader("Content-Encoding") == "gzip":
        body = gzip.decompress(body)
    return resp.status, body.decode("utf-8", "ignore")


def g(s, pat, flags=0):
    m = re.search(pat, s, flags)
    return htmllib.unescape(m.group(1)).strip() if m else ""


def parse_story(s, url):
    d = {"url": url, "slug": url.rstrip("/").rsplit("/", 1)[-1]}
    t = g(s, r'<meta property="og:title" content="([^"]*)"')
    d["title"] = re.sub(r"\s*-\s*Starter Story\s*$", "", t)
    d["description"] = g(s, r'<meta name="description" content="([^"]*)"')[:400]
    d["author"] = g(s, r'<meta property="article:author" content="([^"]*)"')
    d["published"] = g(s, r'<meta property="article:published_time" content="([^"]*)"')[:10]
    d["modified"] = g(s, r'<meta property="article:modified_time" content="([^"]*)"')[:10]
    d["story_id"] = g(s, r'name="current_story_id" id="current_story_id_1" value="([^"]*)"') or \
                    g(s, r'name="additional\[story_id\]" type="hidden" value="([^"]*)"')
    d["category"] = g(s, r'name="additional\[ss_category\]" type="hidden" value="([^"]*)"')
    d["revenue_text"] = g(s, r'class="detail money"[^>]*>\s*<div class="data">([^<]*)</div>')
    d["founders"] = g(s, r'class="detail founders"[^>]*>\s*<div class="data">([^<]*)</div>')
    d["employees"] = g(s, r'class="detail employees"[^>]*>\s*<div class="data">([^<]*)</div>')

    m = re.search(r'<div class="meta-business-details">(.*?)<div class="social">', s, re.S)
    blk = m.group(1) if m else ""
    d["company"] = g(blk, r'class="name">\s*([^<]+?)\s*</div>')
    m = re.search(r'class="website">.*?<a[^>]*href="([^"]*)"[^>]*>([^<]*)</a>', blk, re.S)
    d["website"] = m.group(1).strip() if m else ""
    d["website_label"] = htmllib.unescape(m.group(2).strip()) if m else ""
    d["location"] = g(blk, r'class="location">\s*from\s*<strong>([^<]+)</strong>')
    d["started"] = g(blk, r'class="started">\s*started\s*<strong>([^<]+)</strong>')

    m = re.search(r'<div class="meta-about-starter-details">(.*?)<div class="social">', s, re.S)
    fb = m.group(1) if m else ""
    d["founder_name"] = g(fb, r'class="name">\s*([^<]+?)\s*</div>')
    d["founder_title"] = g(fb, r'class="title">\s*(.*?)\s*</div>', re.S)
    d["founder_title"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", d["founder_title"]).strip())
    d["founder_title"] = re.sub(r"^Founder,\s*", "", d["founder_title"])

    # statement about revenue verification / any "not disclosed" markers
    d["reachable"] = True
    return d


def worker(urls, out_path, err_path, tid):
    global _done
    conn = http.client.HTTPSConnection("www.starterstory.com", timeout=30)
    for url in urls:
        try:
            status, body = fetch(conn, url)
            if status == 200:
                rec = parse_story(body, url)
                with _lock:
                    with open(out_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    _done += 1
                    if _done % 100 == 0:
                        print(f"[{_done}/{_total}] last={rec['slug']}", flush=True)
            elif status in (301, 302, 404, 410):
                with _lock:
                    with open(err_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps({"url": url, "status": status}) + "\n")
                    _done += 1
            else:
                with _lock:
                    with open(err_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps({"url": url, "status": status}) + "\n")
                    _done += 1
        except Exception as e:  # one failed attempt, log, move on
            with _lock:
                with open(err_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"url": url, "error": repr(e)[:200]}) + "\n")
                _done += 1
            try:
                conn.close()
            except Exception:
                pass
            conn = http.client.HTTPSConnection("www.starterstory.com", timeout=30)
        time.sleep(random.uniform(1.0, 1.4))


def main():
    global _total
    urls = [u.strip() for u in open(os.path.join(HERE, "story_urls.txt")) if u.strip()]
    out_path = os.path.join(HERE, "stories_raw.jsonl")
    err_path = os.path.join(HERE, "errors.jsonl")
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path, encoding="utf-8"):
            try:
                done.add(json.loads(line)["url"])
            except Exception:
                pass
    todo = [u for u in urls if u not in done]
    _total = len(urls)
    print("todo", len(todo), "done", len(done), flush=True)
    if not todo:
        return
    n_threads = 1  # keep it gentle: single thread, ~1 req/sec
    chunks = [todo[i::n_threads] for i in range(n_threads)]
    threads = [threading.Thread(target=worker, args=(c, out_path, err_path, i), daemon=True)
               for i, c in enumerate(chunks)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("finished. done=", _done, flush=True)


if __name__ == "__main__":
    main()