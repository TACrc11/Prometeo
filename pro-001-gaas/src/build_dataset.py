"""Merge raw caches into analysis-ready parquet tables."""
from __future__ import annotations

import json

import pandas as pd

from common import PROCESSED, RAW


def build_catalog() -> pd.DataFrame | None:
    rows: list[dict] = []
    for f in sorted((RAW / "steamspy_all").glob("page_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        rows.extend(data.values() if isinstance(data, dict) else data)
    if not rows:
        return None
    df = pd.DataFrame(rows).drop_duplicates("appid").reset_index(drop=True)
    owners = df["owners"].str.replace(",", "", regex=False).str.extract(r"(\d+)\s*\.\.\s*(\d+)").astype("float")
    df["owners_low"], df["owners_high"] = owners[0], owners[1]
    for c in ("price", "initialprice", "discount", "score_rank"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["reviews_total"] = df["positive"].fillna(0) + df["negative"].fillna(0)
    return df


def build_frame() -> pd.DataFrame | None:
    """Sampling frame: every game in Steam Store search (not conditioned on popularity)."""
    rows: list[dict] = []
    for f in sorted((RAW / "store_search").glob("page_*.json")):
        rows.extend(json.loads(f.read_text(encoding="utf-8"))["rows"])
    if not rows:
        return None
    df = pd.DataFrame(rows).drop_duplicates("appid").reset_index(drop=True)
    df["release_dt"] = pd.to_datetime(df["released"], errors="coerce", format="mixed")
    rv = df["review_tooltip"].str.extract(r"(\d+)% of the ([\d,]+) user reviews")
    df["review_pct_pos"] = pd.to_numeric(rv[0], errors="coerce")
    df["review_count"] = pd.to_numeric(rv[1].str.replace(",", "", regex=False), errors="coerce")
    df["tagids"] = df["tagids"].apply(lambda x: "|".join(map(str, x)))
    return df


def build_activity() -> pd.DataFrame | None:
    recs = []
    for f in (RAW / "steamcharts").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        for r in d.get("rows", []):
            recs.append((d["appid"], r["month"], r["avg_players"], r["peak_players"]))
    if not recs:
        return None
    df = pd.DataFrame(recs, columns=["app_id", "month", "avg_players", "peak_players"])
    df["month"] = pd.PeriodIndex(df["month"], freq="M").to_timestamp()
    return df.sort_values(["app_id", "month"]).reset_index(drop=True)


def build_store() -> pd.DataFrame | None:
    recs = [json.loads(f.read_text(encoding="utf-8")) for f in (RAW / "store").glob("*.json")]
    if not recs:
        return None
    df = pd.DataFrame(recs)
    if "release_date" in df:
        df["release_dt"] = pd.to_datetime(df["release_date"], errors="coerce", format="mixed")
    for c in ("genres", "categories", "developers", "publishers"):
        if c in df:
            df[c] = df[c].apply(lambda x: "|".join(dict.fromkeys(x)) if isinstance(x, list) else None)
    return df


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    lines = []
    for name, builder in (("frame", build_frame),
                          ("catalog", build_catalog),
                          ("game_activity_monthly", build_activity),
                          ("store_meta", build_store)):
        df = builder()
        if df is None:
            lines.append(f"{name}: no data yet")
            continue
        df.to_parquet(PROCESSED / f"{name}.parquet", index=False)
        lines.append(f"{name}: {len(df):,} rows, {df.shape[1]} cols")
        if name == "game_activity_monthly":
            lines.append(f"  apps: {df['app_id'].nunique():,}  months: {df['month'].min():%Y-%m} .. {df['month'].max():%Y-%m}")
            lines.append(f"  null avg: {df['avg_players'].isna().sum()}  negative avg: {(df['avg_players'] < 0).sum()}")
    report = "\n".join(lines)
    (PROCESSED / "coverage_report.txt").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
