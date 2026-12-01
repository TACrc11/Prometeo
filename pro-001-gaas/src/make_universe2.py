"""Launch-cohort sampling design (2018-2025 launches), incl. long tail and delisted games."""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import PROCESSED

SEED = 20261123
P = {"listed_rc>=200": 1.0, "listed_rc50-199": 0.15, "listed_rc1-49": 0.05, "listed_rc0": 0.02,
     "delisted_rv>=50": 1.0, "delisted_rv<50": 0.03}


def main() -> None:
    fr = pd.read_parquet(PROCESSED / "frame.parquet")
    hf = pd.read_parquet(PROCESSED / "hf_meta.parquet")
    today = pd.Timestamp.today()

    a = fr[fr["release_dt"].between("2018-01-01", min(today, pd.Timestamp("2025-12-31")))].copy()
    a["rc"] = a["review_count"].fillna(0)
    a["stratum"] = np.select(
        [a["rc"] >= 200, a["rc"] >= 50, a["rc"] >= 1],
        ["listed_rc>=200", "listed_rc50-199", "listed_rc1-49"], "listed_rc0")
    a["population"] = "listed"

    b = hf[~hf["appid"].isin(set(fr["appid"]))].copy()
    b = b[b["release_dt"].between("2018-01-01", "2025-12-31")]
    b["rc"] = b["reviews_total"].fillna(0)
    b["stratum"] = np.where(b["rc"] >= 50, "delisted_rv>=50", "delisted_rv<50")
    b["population"] = "delisted"

    pop = pd.concat([a[["appid", "stratum", "population", "rc"]], b[["appid", "stratum", "population", "rc"]]])
    pop["appid"] = pop["appid"].astype(int)
    pop["stratum_n"] = pop.groupby("stratum")["appid"].transform("size")
    rng = np.random.default_rng(SEED)
    pop["u"] = rng.random(len(pop))
    pop["sampling_prob"] = pop["stratum"].map(P)
    pop["selected"] = pop["u"] < pop["sampling_prob"]

    import hashlib

    import launch_dates
    ld = launch_dates.get()
    cand = ld[(ld >= "2018-01-01") & (ld <= "2025-12-31")]
    sup = fr[fr["appid"].isin(set(cand.index) - set(pop["appid"]))].copy()
    sup["rc"] = sup["review_count"].fillna(0)
    sup["stratum"] = np.select([sup["rc"] >= 200, sup["rc"] >= 50, sup["rc"] >= 1],
                               ["listed_rc>=200", "listed_rc50-199", "listed_rc1-49"], "listed_rc0")
    sup["population"] = "listed_ea_supplement"
    sup = sup[["appid", "stratum", "population", "rc"]].copy()
    sup["appid"] = sup["appid"].astype(int)
    sup["u"] = [int(hashlib.sha256(f"{SEED}-{a}".encode()).hexdigest()[:12], 16) / 16 ** 12 for a in sup["appid"]]
    sup["sampling_prob"] = sup["stratum"].map(P)
    sup["selected"] = sup["u"] < sup["sampling_prob"]
    pop = pd.concat([pop, sup], ignore_index=True)
    pop["stratum_n"] = pop.groupby("stratum")["appid"].transform("size")
    print(f"EA supplement: {len(sup):,} games, {int(sup['selected'].sum()):,} selected")
    pop.to_csv(PROCESSED / "population2.csv", index=False)
    sel = pop[pop["selected"]].copy()
    order = {k: i for i, k in enumerate(P)}
    sel = sel.sort_values(["stratum", "rc"], key=lambda s: s.map(order) if s.name == "stratum" else -s)
    sel[["appid", "stratum", "sampling_prob", "population"]].to_csv(PROCESSED / "universe2.csv", index=False)
    (PROCESSED / "universe2_appids.txt").write_text("\n".join(map(str, sel["appid"])), encoding="utf-8")

    import os
    have = {int(f[:-5]) for f in os.listdir(PROCESSED.parent / "raw" / "steamcharts") if f.endswith(".json")}
    print(pop.groupby("stratum").agg(population=("appid", "size"), selected=("selected", "sum")).to_string())
    todo = sel[~sel["appid"].isin(have)]
    print(f"selected {len(sel):,}; already cached {len(sel) - len(todo):,}; to fetch {len(todo):,} (~{len(todo)/500:.0f} min at 500/min)")


if __name__ == "__main__":
    main()
