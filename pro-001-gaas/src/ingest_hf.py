"""Slim the FronkonGames Hugging Face dump (cc-by-4.0, snapshot 2026-11-08)."""
from __future__ import annotations

import pandas as pd
import pyarrow.parquet as pq

from common import PROCESSED, RAW

KEEP = ["appID", "name", "release_date", "estimated_owners", "peak_ccu", "price", "dlc_count",
        "windows", "mac", "linux", "metacritic_score", "positive", "negative", "achievements",
        "recommendations", "average_playtime_forever", "median_playtime_forever",
        "developers", "publishers", "categories", "genres"]

MULTI = {"Multi-player", "Online PvP", "Online Co-op", "MMO", "Cross-Platform Multiplayer",
         "PvP", "Co-op", "Shared/Split Screen", "LAN PvP", "LAN Co-op"}
ONLINE = {"Online PvP", "Online Co-op", "MMO", "Cross-Platform Multiplayer"}


def main() -> None:
    t = pq.read_table(RAW / "hf_fronkongames" / "train.parquet", columns=KEEP)
    df = t.to_pandas()
    df = df.rename(columns={"appID": "appid"})
    df["appid"] = pd.to_numeric(df["appid"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["appid"]).drop_duplicates("appid")
    df["release_dt"] = pd.to_datetime(df["release_date"], errors="coerce", format="mixed")
    df["reviews_total"] = df["positive"].fillna(0) + df["negative"].fillna(0)
    own = df["estimated_owners"].str.extract(r"(\d+)\s*-\s*(\d+)").astype(float)
    df["owners_low"], df["owners_high"] = own[0], own[1]
    cats = df["categories"].apply(lambda x: set(x) if x is not None else set())
    df["is_multiplayer"] = cats.apply(lambda s: bool(s & MULTI))
    df["is_online_multi"] = cats.apply(lambda s: bool(s & ONLINE))
    df["is_mmo"] = cats.apply(lambda s: "MMO" in s)
    df["is_free"] = df["price"].fillna(0).eq(0)
    for c in ("developers", "publishers", "categories", "genres"):
        df[c] = df[c].apply(lambda x: "|".join(dict.fromkeys(x)) if x is not None else None)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PROCESSED / "hf_meta.parquet", index=False)
    print(f"hf_meta: {len(df):,} rows")
    print(f"  >=50 reviews: {(df['reviews_total'] >= 50).sum():,}   >=500: {(df['reviews_total'] >= 500).sum():,}")
    print(f"  multiplayer: {df['is_multiplayer'].sum():,}  online multi: {df['is_online_multi'].sum():,}  free: {df['is_free'].sum():,}")


if __name__ == "__main__":
    main()
