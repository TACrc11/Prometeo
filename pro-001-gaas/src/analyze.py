"""Live-service player mass, share, concentration, entry cohorts."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test

import launch_dates
from common import PROCESSED
from labels import CORE_A, EXTENDED_B, REVIEWED_TOP_N

OUT = PROCESSED / "analysis"
LAST_FULL_MONTH = pd.Timestamp("2026-10-01")
START = pd.Timestamp("2018-01-01")


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    act = act[act["month"] <= LAST_FULL_MONTH]
    hf = pd.read_parquet(PROCESSED / "hf_meta.parquet")
    fr = pd.read_parquet(PROCESSED / "frame.parquet")
    meta = fr[["appid", "name", "release_dt", "review_count"]].merge(
        hf[["appid", "categories", "genres", "price", "is_free"]], on="appid", how="outer")
    hf_names = hf.set_index("appid")
    meta["name"] = meta["name"].fillna(meta["appid"].map(hf_names["name"]))
    meta["release_dt"] = meta["release_dt"].fillna(meta["appid"].map(hf_names["release_dt"]))
    ld = launch_dates.get()
    meta["release_dt"] = meta["appid"].map(ld).fillna(meta["release_dt"])
    return act, meta


def classify(act: pd.DataFrame, meta: pd.DataFrame) -> pd.DataFrame:
    mx = act.groupby("app_id")["avg_players"].max().rename("max_avg")
    m = meta.merge(mx, left_on="appid", right_index=True, how="inner")
    m = m.sort_values("max_avg", ascending=False).reset_index(drop=True)
    m["rank_peak"] = np.arange(1, len(m) + 1)
    m["reviewed"] = (m["rank_peak"] <= REVIEWED_TOP_N) | m["appid"].isin(list(CORE_A) + list(EXTENDED_B))

    cat = m["categories"].fillna("")
    gen = m["genres"].fillna("")
    online = cat.str.contains("Online PvP|Online Co-op|MMO|Cross-Platform Multiplayer|PvP|Co-op") | \
        gen.str.contains("Massively Multiplayer")
    monet = m["is_free"].fillna(False).astype(bool) | cat.str.contains("MMO") | gen.str.contains("Massively|Free To Play")
    m["proxy"] = online & monet
    m["online"] = online

    m["label"] = "non-LS"
    m.loc[m["appid"].isin(EXTENDED_B), "label"] = "B"
    m.loc[m["appid"].isin(CORE_A), "label"] = "A"
    unrev = ~m["reviewed"]
    m.loc[unrev & m["proxy"], "label"] = "proxy"
    m["ls_strict"] = m["label"].eq("A")
    m["ls_broad"] = m["label"].isin(["A", "B", "proxy"])
    m["ls_curated"] = m["label"].isin(["A", "B"])
    return m


def monthly_tables(act: pd.DataFrame, cls: pd.DataFrame) -> dict[str, pd.DataFrame]:
    d = act.merge(cls[["appid", "name", "label", "ls_strict", "ls_broad", "ls_curated", "release_dt"]],
                  left_on="app_id", right_on="appid", how="left")
    d[["ls_strict", "ls_broad", "ls_curated"]] = d[["ls_strict", "ls_broad", "ls_curated"]].fillna(False)
    rows = []
    for month, g in d.groupby("month"):
        tot = g["avg_players"].sum()
        s = g["avg_players"] / tot
        ls = g[g["ls_broad"]]
        lsum = ls["avg_players"].sum()
        sl = ls["avg_players"] / lsum if lsum else ls["avg_players"]
        top3_ids = ls.nlargest(3, "avg_players")["app_id"]
        rows.append({
            "month": month,
            "games": len(g),
            "total_players": tot,
            "ls_strict": g.loc[g["ls_strict"], "avg_players"].sum(),
            "ls_curated": g.loc[g["ls_curated"], "avg_players"].sum(),
            "ls_broad": lsum,
            "ls_broad_ex_top3": lsum - ls.loc[ls["app_id"].isin(top3_ids), "avg_players"].sum(),
            "ls_pre2018": ls.loc[ls["release_dt"] < "2018-01-01", "avg_players"].sum(),
            "ls_2018_21": ls.loc[(ls["release_dt"] >= "2018-01-01") & (ls["release_dt"] < "2022-01-01"), "avg_players"].sum(),
            "ls_2022plus": ls.loc[ls["release_dt"] >= "2022-01-01", "avg_players"].sum(),
            "ls_top3_share_of_ls": ls.nlargest(3, "avg_players")["avg_players"].sum() / lsum if lsum else np.nan,
            "top5_share_all": s.nlargest(5).sum(),
            "top10_share_all": s.nlargest(10).sum(),
            "top20_share_all": s.nlargest(20).sum(),
            "hhi_all": (s ** 2).sum() * 10000,
            "ls_top5_share_within": sl.nlargest(5).sum() if len(ls) else np.nan,
            "ls_hhi_within": (sl ** 2).sum() * 10000 if len(ls) else np.nan,
            "n_ls_ge1k": int((ls["avg_players"] >= 1000).sum()),
            "n_all_ge1k": int((g["avg_players"] >= 1000).sum()),
            "n_ls_ge10k": int((ls["avg_players"] >= 10000).sum()),
        })
    mt = pd.DataFrame(rows).sort_values("month").reset_index(drop=True)
    for c in ("ls_strict", "ls_curated", "ls_broad"):
        mt[c + "_share"] = mt[c] / mt["total_players"]
    return {"monthly": mt, "detail": d}


def yearly_top(d: pd.DataFrame, year_list=(2018, 2020, 2022, 2024, 2026), n=10) -> pd.DataFrame:
    d = d[d["ls_broad"]].copy()
    d["year"] = d["month"].dt.year
    out = []
    for y in year_list:
        g = d[d["year"] == y].groupby(["app_id", "name"])["avg_players"].mean().sort_values(ascending=False).head(n)
        for rank, ((aid, name), v) in enumerate(g.items(), 1):
            out.append({"year": y, "rank": rank, "app_id": aid, "name": name, "avg_players": v})
    return pd.DataFrame(out)


def cohorts(act: pd.DataFrame, cls: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Launch cohorts 2018-2025. month 0 = release month."""
    recs = []
    by_app = {k: g.set_index("month")["avg_players"] for k, g in act.groupby("app_id")}
    for r in cls.itertuples():
        if pd.isna(r.release_dt) or r.release_dt < START or r.release_dt > pd.Timestamp("2025-10-31"):
            continue
        s = by_app.get(r.appid)
        if s is None:
            continue
        m0 = r.release_dt.to_period("M").to_timestamp()
        if (s.index.min() - m0).days > 62:
            continue
        idx = pd.date_range(m0, LAST_FULL_MONTH, freq="MS")
        ser = s.reindex(idx)
        base = ser.iloc[:3].max()
        if not base or np.isnan(base):
            continue
        rel = ser / base
        below = np.where((rel.values < 0.20) & (np.arange(len(rel)) >= 3))[0]
        event = len(below) > 0
        dur = int(below[0]) if event else len(rel) - 1
        recs.append({
            "appid": r.appid, "name": r.name, "label": r.label, "ls_broad": r.ls_broad,
            "ls_curated": r.ls_curated, "proxy_ls": bool(r.proxy), "online": bool(r.online), "year": m0.year, "baseline": base,
            "ret3": rel.iloc[3] if len(rel) > 3 else np.nan,
            "ret6": rel.iloc[6] if len(rel) > 6 else np.nan,
            "ret12": rel.iloc[12] if len(rel) > 12 else np.nan,
            "dur": dur, "event": event,
        })
    c = pd.DataFrame(recs)
    return c, {}


def survival(c: pd.DataFrame) -> dict:
    out = {}
    big = c[c["baseline"] >= 1000]
    out["n_cohort_all"], out["n_cohort_1k"] = len(c), len(big)
    grp = {"LS (A+B)": big[big["ls_curated"]],
           "LS rule-proxy (F2P/MMO online)": big[big["proxy_ls"]],
           "Non-LS online": big[~big["ls_broad"] & big["online"]],
           "Non-LS": big[~big["ls_broad"]]}
    km_rows = []
    for k, g in grp.items():
        kmf = KaplanMeierFitter().fit(g["dur"], g["event"], label=k)
        sf = kmf.survival_function_.reset_index()
        sf.columns = ["t", "surv"]
        sf["group"] = k
        km_rows.append(sf)
        out[f"{k}_n"] = len(g)
        out[f"{k}_median_surv_months"] = float(kmf.median_survival_time_) if np.isfinite(kmf.median_survival_time_) else None
        for t in (6, 12, 24):
            out[f"{k}_S{t}"] = float(kmf.predict(t))
        out[f"{k}_ret12_median"] = float(g["ret12"].median())
    a = grp["LS (A+B)"]
    for other in ("Non-LS", "Non-LS online"):
        b = grp[other]
        lr = logrank_test(a["dur"], b["dur"], a["event"], b["event"])
        out[f"logrank_p_vs_{other}"] = float(lr.p_value)
    yr = a.groupby("year").agg(n=("appid", "size"), ret12_median=("ret12", "median"))
    out["ls_by_launch_year"] = {int(k): {"n": int(v.n), "ret12_median": None if pd.isna(v.ret12_median) else float(v.ret12_median)}
                                for k, v in yr.iterrows()}
    pd.concat(km_rows).to_csv(OUT / "km_curves.csv", index=False)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    act, meta = load()
    cls = classify(act, meta)
    cls.to_csv(OUT / "classification.csv", index=False)
    tabs = monthly_tables(act, cls)
    mt, detail = tabs["monthly"], tabs["detail"]
    mt.to_csv(OUT / "monthly.csv", index=False)
    yt = yearly_top(detail)
    yt.to_csv(OUT / "top_ls_by_year.csv", index=False)
    c, _ = cohorts(act, cls)
    c.to_csv(OUT / "cohorts.csv", index=False)
    res = survival(c)
    def at(m):
        return mt.loc[mt["month"] == pd.Timestamp(m)].iloc[0]
    res["headline"] = {
        m: {k: float(at(m)[k]) for k in ("total_players", "ls_strict", "ls_curated", "ls_broad",
                                         "ls_broad_share", "ls_strict_share", "top5_share_all", "hhi_all",
                                         "n_ls_ge1k", "ls_broad_ex_top3")}
        for m in ("2018-10-01", "2020-10-01", "2022-10-01", "2024-10-01", "2026-10-01")
    }
    res["classification_counts"] = cls["label"].value_counts().to_dict()
    res["apps_with_data"] = int(act["app_id"].nunique())
    (OUT / "results.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps(res, indent=2, default=float))


if __name__ == "__main__":
    main()
