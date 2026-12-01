"""Update cadence per app from the official Steam News API (no key)."""
from __future__ import annotations

import argparse
import json
import time

import pandas as pd

import launch_dates
from common import PROCESSED, RAW, RateLimiter, get_with_retry, make_session

OUT = RAW / "news"
URL = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=3000)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    ap.add_argument("--interval", type=float, default=0.5)
    args = ap.parse_args()
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    order = act.groupby("app_id")["avg_players"].max().sort_values(ascending=False).index[: args.top]
    ld = launch_dates.get()
    OUT.mkdir(parents=True, exist_ok=True)
    s, rl = make_session(), RateLimiter(args.interval)
    done = 0
    for i, a in enumerate(order):
        if i % args.nshards != args.shard:
            continue
        f = OUT / f"{a}.json"
        if f.exists():
            continue
        launch = ld.get(a)
        end = (launch + pd.DateOffset(months=24)) if launch is not None and not pd.isna(launch) else pd.Timestamp("2026-11-01")
        rl.wait()
        r = get_with_retry(s, URL, params={"appid": int(a), "count": 500, "maxlength": 1,
                                           "feeds": "steam_community_announcements",
                                           "enddate": int(end.timestamp())}, timeout=30, backoff=10)
        if r.status_code != 200:
            rec = {"appid": int(a), "status": r.status_code, "items": []}
        else:
            j = r.json().get("appnews", {})
            rec = {"appid": int(a), "status": 200, "enddate": str(end.date()),
                   "items": [{"date": x["date"], "patch": "patchnotes" in (x.get("tags") or [])} for x in j.get("newsitems", [])]}
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec), encoding="utf-8")
        tmp.replace(f)
        done += 1
        if done % 200 == 0:
            print(time.strftime("%H:%M:%S"), "fetched", done, flush=True)
    print("finished", done)


if __name__ == "__main__":
    main()
