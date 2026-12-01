"""Monthly avg/peak concurrent players per app from SteamCharts."""
from __future__ import annotations

import argparse
import html
import json
import re
import time
from datetime import datetime, timezone

import requests

from common import RAW, RateLimiter, make_session

OUT = RAW / "steamcharts"
URL = "https://steamcharts.com/app/{appid}"

ROW_RE = re.compile(
    r'<td class="month-cell left[^"]*">\s*(?P<month>[^<]+?)\s*</td>\s*'
    r'<td class="right num-f[^"]*">\s*(?P<avg>[-\d.]+)\s*</td>.*?'
    r'<td class="right num[^"]*">\s*(?P<peak>\d+)\s*</td>',
    re.S,
)
TITLE_RE = re.compile(r'<title>(.*?) - Steam Charts</title>', re.S)


def parse_page(text: str) -> dict:
    m = TITLE_RE.search(text)
    name = html.unescape(m.group(1).strip()) if m else None
    rows = []
    for mm in ROW_RE.finditer(text):
        label = mm.group("month").strip()
        if label == "Last 30 Days":
            continue
        try:
            month = datetime.strptime(label, "%B %Y").strftime("%Y-%m")
        except ValueError:
            continue
        rows.append({"month": month, "avg_players": float(mm.group("avg")),
                     "peak_players": int(mm.group("peak"))})
    return {"name": name, "rows": rows}


def fetch_app(session, appid: int) -> dict:
    url = URL.format(appid=appid)
    r = None
    for attempt in range(3):
        try:
            r = session.get(url, timeout=30)
        except requests.RequestException:
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code == 429:
            time.sleep(30 * (attempt + 1))
            continue
        break
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if r is None or r.status_code == 429:
        raise RuntimeError(f"app {appid}: throttled / unreachable")
    if r.status_code in (404, 500):
        return {"appid": appid, "status": r.status_code, "fetched_at": now, "name": None, "rows": []}
    if r.status_code != 200:
        raise RuntimeError(f"app {appid}: HTTP {r.status_code}")
    parsed = parse_page(r.text)
    return {"appid": appid, "status": 200, "fetched_at": now, **parsed}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--appids", type=int, nargs="*", default=[])
    ap.add_argument("--appid-file", type=str)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--interval", type=float, default=1.0)
    ap.add_argument("--shard", type=int, default=0, help="this worker's index (0-based)")
    ap.add_argument("--nshards", type=int, default=1, help="number of parallel workers")
    args = ap.parse_args()

    appids = list(args.appids)
    if args.appid_file:
        appids += [int(x) for x in open(args.appid_file).read().split()]
    if args.limit:
        appids = appids[: args.limit]
    appids = appids[args.shard :: args.nshards]

    OUT.mkdir(parents=True, exist_ok=True)
    s = make_session()
    rl = RateLimiter(args.interval)
    done = skipped = 0
    for appid in appids:
        f = OUT / f"{appid}.json"
        if f.exists():
            skipped += 1
            continue
        rl.wait()
        try:
            rec = fetch_app(s, appid)
        except RuntimeError as exc:
            print(f"{appid}: {exc}", flush=True)
            continue
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec), encoding="utf-8")
        tmp.replace(f)
        done += 1
        if done % 100 == 0:
            print(f"{time.strftime('%H:%M:%S')} fetched={done} skipped={skipped}", flush=True)
    print(f"finished: fetched={done} skipped={skipped}")


if __name__ == "__main__":
    main()
