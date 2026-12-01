"""Full developer-announcement history (2018-2026) for the most-played games (incumbents)."""
from __future__ import annotations

import argparse
import json
import time

import pandas as pd

from common import PROCESSED, RAW, RateLimiter, get_with_retry, make_session

OUT = RAW / "news_full"
URL = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/"
STOP = int(pd.Timestamp("2018-01-01").timestamp())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=1200)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    ap.add_argument("--interval", type=float, default=0.5)
    args = ap.parse_args()
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    act = act[act["month"] >= "2019-01-01"]
    order = act.groupby("app_id")["avg_players"].mean().sort_values(ascending=False).index[: args.top]
    OUT.mkdir(parents=True, exist_ok=True)
    s, rl = make_session(), RateLimiter(args.interval)
    done = 0
    for i, a in enumerate(order):
        if i % args.nshards != args.shard:
            continue
        f = OUT / f"{a}.json"
        if f.exists():
            continue
        items, end, pages = {}, int(pd.Timestamp("2026-11-24").timestamp()), 0
        while pages < 12:
            rl.wait()
            r = get_with_retry(s, URL, params={"appid": int(a), "count": 500, "maxlength": 1,
                                               "feeds": "steam_community_announcements", "enddate": end},
                               timeout=30, backoff=10)
            pages += 1
            if r.status_code != 200:
                break
            got = r.json().get("appnews", {}).get("newsitems", [])
            for x in got:
                items[x["gid"]] = {"date": x["date"], "patch": "patchnotes" in (x.get("tags") or [])}
            if len(got) < 500:
                break
            oldest = min(x["date"] for x in got)
            if oldest < STOP:
                break
            end = oldest - 1
        rec = {"appid": int(a), "items": sorted(items.values(), key=lambda x: x["date"])}
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec), encoding="utf-8")
        tmp.replace(f)
        done += 1
        if done % 100 == 0:
            print(time.strftime("%H:%M:%S"), "apps", done, flush=True)
    print("finished", done)


if __name__ == "__main__":
    main()
