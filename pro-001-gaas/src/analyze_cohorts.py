"""Weighted launch-cohort analysis (2018-2025 launches) incl. long tail + delisted."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter

import launch_dates
from common import PROCESSED, RAW
from labels import CORE_A, EXTENDED_B

OUT = PROCESSED / "analysis"
LAST = pd.Timestamp("2026-10-01")
RNG = np.random.default_rng(7)


def build() -> pd.DataFrame:
    pop = pd.read_csv(PROCESSED / "population2.csv")
    sel = pop[pop["selected"]].copy()
    fr = pd.read_parquet(PROCESSED / "frame.parquet")[["appid", "name", "release_dt"]]
    hf = pd.read_parquet(PROCESSED / "hf_meta.parquet")[["appid", "name", "release_dt", "categories", "genres", "is_free"]]
    meta = hf.rename(columns={"name": "hf_name", "release_dt": "hf_dt"}).merge(fr, on="appid", how="outer")
    meta["release_dt"] = meta["release_dt"].fillna(meta["hf_dt"])
    meta["release_dt"] = meta["appid"].map(launch_dates.get()).fillna(meta["release_dt"])
    meta["name"] = meta["name"].fillna(meta["hf_name"])
    sel = sel.merge(meta[["appid", "name", "release_dt", "categories", "genres", "is_free"]], on="appid", how="left")

    cat, gen = sel["categories"].fillna(""), sel["genres"].fillna("")
    online = cat.str.contains("Online PvP|Online Co-op|MMO|Cross-Platform Multiplayer|PvP|Co-op") | gen.str.contains("Massively Multiplayer")
    monet = sel["is_free"].fillna(False).astype(bool) | cat.str.contains("MMO") | gen.str.contains("Massively|Free To Play")
    curated = sel["appid"].isin(list(CORE_A) + list(EXTENDED_B))
    sel["online"] = online
    sel["ls"] = curated | (online & monet)
    sel["group"] = np.where(sel["ls"], "LS", np.where(online, "Online no LS", "Otros"))

    recs = []
    for r in sel.itertuples():
        f = RAW / "steamcharts" / f"{r.appid}.json"
        if not f.exists():
            continue
        if pd.isna(r.release_dt) or not (pd.Timestamp("2018-01-01") <= r.release_dt <= pd.Timestamp("2025-12-31")):
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        m0 = r.release_dt.to_period("M").to_timestamp()
        idx = pd.date_range(m0, LAST, freq="MS")
        if d.get("rows"):
            s = pd.Series({pd.Timestamp(x["month"] + "-01"): x["avg_players"] for x in d["rows"]}).reindex(idx).fillna(0.0)
        else:
            s = pd.Series(0.0, index=idx)
        base = float(s.iloc[:3].max())
        rel = s / base if base > 0 else s * np.nan
        below = np.where((rel.values < 0.20) & (np.arange(len(rel)) >= 3))[0] if base > 0 else []
        recs.append({
            "appid": r.appid, "name": r.name, "population": r.population, "stratum": r.stratum,
            "w": 1.0 / r.sampling_prob, "group": r.group, "ls": r.ls, "year": m0.year,
            "has_record": bool(d.get("rows")), "baseline": base,
            "m12": float(s.iloc[12]) if len(s) > 12 else np.nan,
            "dur": int(below[0]) if len(below) else len(s) - 1, "event": len(below) > 0,
        })
    return pd.DataFrame(recs)


def wmean(x: pd.Series, w: pd.Series) -> float:
    return float((x * w).sum() / w.sum()) if w.sum() else np.nan


def boot_ci(df: pd.DataFrame, fn, reps: int = 300) -> tuple[float, float]:
    vals = []
    groups = [g.index.values for _, g in df.groupby("stratum")]
    for _ in range(reps):
        idx = np.concatenate([RNG.choice(ix, len(ix), replace=True) for ix in groups])
        vals.append(fn(df.loc[idx]))
    return float(np.nanpercentile(vals, 2.5)), float(np.nanpercentile(vals, 97.5))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    c = build()
    c.to_csv(OUT / "cohort_weighted.csv", index=False)
    c["reach1k"] = c["baseline"] >= 1000
    c["reach100"] = c["baseline"] >= 100
    c["alive12"] = (c["m12"] >= 1000) & c["m12"].notna()
    c12 = c[c["m12"].notna()].reset_index(drop=True)

    res: dict = {"n_sampled": len(c), "est_population": float(c["w"].sum()),
                 "est_population_by_year": c.groupby("year")["w"].sum().round(0).to_dict()}
    rows = []
    for g in ("LS", "Online no LS", "Otros", "Todos"):
        s = c if g == "Todos" else c[c["group"] == g].reset_index(drop=True)
        s12 = c12 if g == "Todos" else c12[c12["group"] == g].reset_index(drop=True)
        r = {"group": g, "n_sampled": len(s), "est_launches": float(s["w"].sum())}
        for k, d in (("reach100", s), ("reach1k", s), ("alive12", s12)):
            r[k] = wmean(d[k], d["w"])
            r[k + "_lo"], r[k + "_hi"] = boot_ci(d.reset_index(drop=True), lambda x, k=k: wmean(x[k], x["w"]))
        r["alive12_given_reach1k"] = wmean(s12.loc[s12["reach1k"], "alive12"], s12.loc[s12["reach1k"], "w"])
        r["est_reach1k_launches"] = float((s["w"] * s["reach1k"]).sum())
        rows.append(r)
    pd.DataFrame(rows).to_csv(OUT / "entry_by_group.csv", index=False)
    res["by_group"] = rows

    yr = []
    for (y, g), s in c.groupby(["year", "group"]):
        s12 = s[s["m12"].notna()]
        yr.append({"year": y, "group": g, "n": len(s), "est_launches": float(s["w"].sum()),
                   "reach1k": wmean(s["reach1k"], s["w"]),
                   "est_reach1k": float((s["w"] * s["reach1k"]).sum()),
                   "alive12": wmean(s12["alive12"], s12["w"]) if len(s12) else np.nan})
    pd.DataFrame(yr).to_csv(OUT / "entry_by_year.csv", index=False)

    big = c[c["reach1k"]]
    km_rows, km = [], {}
    for g in ("LS", "Online no LS", "Otros"):
        d = big[big["group"] == g]
        kmf = KaplanMeierFitter().fit(d["dur"], d["event"], weights=d["w"], label=g)
        sf = kmf.survival_function_.reset_index()
        sf.columns = ["t", "surv"]
        sf["group"] = g
        km_rows.append(sf)
        km[g] = {"n": len(d), "S6": float(kmf.predict(6)), "S12": float(kmf.predict(12)), "S24": float(kmf.predict(24))}
    pd.concat(km_rows).to_csv(OUT / "km_weighted.csv", index=False)
    res["km"] = km
    res["delisted_share_of_sample"] = float((c["population"] == "delisted").mean())
    res["no_record_share_weighted"] = float(1 - wmean(c["has_record"], c["w"]))
    (OUT / "results_cohorts.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(pd.DataFrame(rows).round(3).to_string())
    print(json.dumps(km, indent=1))
    print("est population:", res["est_population"], "sampled:", len(c))


if __name__ == "__main__":
    main()
