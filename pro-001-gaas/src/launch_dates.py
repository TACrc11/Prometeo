"""Effective launch date per app (fixes early-access / re-release mis-dating)."""
from __future__ import annotations

import pandas as pd

from common import PROCESSED

REDATE_DAYS = 90


def build() -> pd.DataFrame:
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    mx = act.groupby("app_id")["avg_players"].transform("max")
    on = act[(act["avg_players"] >= 0.10 * mx) & (act["avg_players"] >= 50)]
    first = on.groupby("app_id")["month"].min().rename("first_active")
    fr = pd.read_parquet(PROCESSED / "frame.parquet")[["appid", "release_dt"]].rename(columns={"release_dt": "store_dt"})
    hf = pd.read_parquet(PROCESSED / "hf_meta.parquet")[["appid", "release_dt"]].rename(columns={"release_dt": "hf_dt"})
    d = fr.merge(hf, on="appid", how="outer").merge(first, left_on="appid", right_index=True, how="left")
    d["appid"] = d["appid"].astype(int)
    d["launch_dt"] = d[["store_dt", "hf_dt", "first_active"]].min(axis=1)
    ref = d["store_dt"].fillna(d["hf_dt"])
    d["redated"] = (ref - d["launch_dt"]).dt.days > REDATE_DAYS
    return d


def get() -> pd.Series:
    """Appid -> effective launch date (builds the cache if missing)."""
    f = PROCESSED / "launch_dates.parquet"
    if not f.exists():
        build().to_parquet(f, index=False)
    d = pd.read_parquet(f)
    return d.set_index("appid")["launch_dt"]


if __name__ == "__main__":
    d = build()
    d.to_parquet(PROCESSED / "launch_dates.parquet", index=False)
    print(f"apps: {len(d):,}  redated (> {REDATE_DAYS} days earlier than store date): {int(d['redated'].sum()):,}")
