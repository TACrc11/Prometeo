"""Full game list from Steam Store search."""
from __future__ import annotations

import argparse
import html
import json
import re
import time

from common import RAW, RateLimiter, get_with_retry, make_session

URL = "https://store.steampowered.com/search/results/"
OUT = RAW / "store_search"
PAGE = 100

ROW_SPLIT = re.compile(r'(?=<a href="https://store\.steampowered\.com/(?:app|bundle|sub)/)')
APPID = re.compile(r'data-ds-appid="([\d,]+)"')
TAGS = re.compile(r'data-ds-tagids="\[([\d,]*)\]"')
TITLE = re.compile(r'<span class="title">(.*?)</span>', re.S)
REL = re.compile(r'search_released[^>]*>\s*([^<]*?)\s*</div>', re.S)
REVIEW = re.compile(r'data-tooltip-html="([^"]*)"')
PRICE = re.compile(r'data-price-final="(\d+)"')
DISC = re.compile(r'data-discount="(\d+)"')


def parse_rows(h: str) -> list[dict]:
    rows = []
    for blk in ROW_SPLIT.split(h):
        m = APPID.search(blk)
        if not m or "," in m.group(1):
            continue
        t, rel, rv, pr = (TITLE.search(blk), REL.search(blk), REVIEW.search(blk), PRICE.search(blk))
        tags = TAGS.search(blk)
        rows.append({
            "appid": int(m.group(1)),
            "name": html.unescape(t.group(1).strip()) if t else None,
            "released": rel.group(1).strip() if rel else None,
            "review_tooltip": html.unescape(rv.group(1)).replace("<br>", " | ") if rv else None,
            "price_cents": int(pr.group(1)) if pr else None,
            "tagids": [int(x) for x in tags.group(1).split(",") if x] if tags else [],
        })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--interval", type=float, default=1.5)
    ap.add_argument("--max-pages", type=int, default=3000)
    ap.add_argument("--shard", type=int, default=0, help="this worker's index (0-based)")
    ap.add_argument("--nshards", type=int, default=1, help="number of parallel workers")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    s = make_session()
    rl = RateLimiter(args.interval)
    total = None
    for p in range(args.max_pages):
        if p % args.nshards != args.shard:
            continue
        f = OUT / f"page_{p:05d}.json"
        if f.exists():
            continue
        start = p * PAGE
        if total is not None and start >= total:
            print(f"reached total_count={total}; done")
            return
        rl.wait()
        r = get_with_retry(s, URL, params={
            "query": "", "start": start, "count": PAGE, "category1": 998,
            "sort_by": "Released_DESC", "infinite": 1, "cc": "us", "l": "en"},
            timeout=45, backoff=20)
        if r.status_code != 200:
            print(f"page {p}: HTTP {r.status_code}, stopping")
            return
        d = r.json()
        total = d.get("total_count", total)
        rows = parse_rows(d.get("results_html", ""))
        if not rows and (total is None or start >= total):
            print(f"page {p}: empty, done (total={total})")
            return
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps({"start": start, "total_count": total, "rows": rows}), encoding="utf-8")
        tmp.replace(f)
        if p % 20 == 0:
            print(f"{time.strftime('%H:%M:%S')} page {p} start={start} total={total} rows={len(rows)}", flush=True)


if __name__ == "__main__":
    main()
