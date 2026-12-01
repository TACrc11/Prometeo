"""Fetch lists for the monthly-history census (ordered by review count, biggest first)."""
from __future__ import annotations

import pandas as pd

from common import PROCESSED


def main() -> None:
    today = pd.Timestamp.today()
    hf = pd.read_parquet(PROCESSED / "hf_meta.parquet")
    h = hf[(hf["reviews_total"] >= 50) & hf["release_dt"].notna() & (hf["release_dt"] <= today)]
    h = h.sort_values("reviews_total", ascending=False)
    (PROCESSED / "census_hf_appids.txt").write_text("\n".join(map(str, h["appid"])), encoding="utf-8")
    fr = pd.read_parquet(PROCESSED / "frame.parquet")
    fr = fr[fr["release_dt"].notna() & (fr["release_dt"] <= today) & (fr["review_count"].fillna(0) >= 500)]
    fr = fr.sort_values("review_count", ascending=False)
    (PROCESSED / "census_frame_appids.txt").write_text("\n".join(map(str, fr["appid"])), encoding="utf-8")
    print(f"census_hf: {len(h):,}  census_frame: {len(fr):,}")


if __name__ == "__main__":
    main()
