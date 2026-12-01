"""Can the first months predict whether a launch is still alive at month 12?"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

import launch_dates
from common import PROCESSED

OUT = PROCESSED / "analysis"


def main() -> None:
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    act = act[act["month"] <= "2026-10-01"]
    ld = launch_dates.get()
    cls = pd.read_csv(OUT / "classification.csv").set_index("appid")
    ls_ids = set(cls.index[cls["label"].isin(["A", "B", "proxy"])])
    rows = []
    for a, g in act.groupby("app_id"):
        rd = ld.get(a)
        if rd is None or pd.isna(rd) or not (pd.Timestamp("2018-01-01") <= rd <= pd.Timestamp("2025-10-31")):
            continue
        g = g.set_index("month")
        idx = pd.date_range(rd.to_period("M").to_timestamp(), "2026-10-01", freq="MS")
        avg = g["avg_players"].reindex(idx).fillna(0.0).values
        pk = g["peak_players"].reindex(idx).fillna(0.0).values
        if len(avg) < 13:
            continue
        base = avg[:3].max()
        if base < 1000:
            continue
        rows.append({"appid": a, "year": idx[0].year, "ls": float(a in ls_ids),
                     "m1_m0": min(avg[1] / max(avg[0], 1), 5), "m2_m1": min(avg[2] / max(avg[1], 1), 5),
                     "m2_base": avg[2] / base, "peak_avg1": pk[1] / max(avg[1], 1), "peak_avg2": pk[2] / max(avg[2], 1),
                     "logbase": np.log(base), "y": float(avg[12] >= 0.2 * base)})
    d = pd.DataFrame(rows).replace([np.inf, -np.inf], np.nan).fillna(0.0)
    feats = ["m1_m0", "m2_m1", "m2_base", "peak_avg1", "peak_avg2", "logbase", "ls"]
    tr, te = d[d["year"] <= 2022], d[d["year"] >= 2023]
    clf = LogisticRegression(max_iter=3000).fit(tr[feats], tr["y"])
    p = clf.predict_proba(te[feats])[:, 1]
    res = {"n_train": len(tr), "n_test": len(te), "base_rate_train": float(tr["y"].mean()),
           "base_rate_test": float(te["y"].mean()),
           "auc_model": float(roc_auc_score(te["y"], p)),
           "auc_naive_m2_base": float(roc_auc_score(te["y"], te["m2_base"]))}
    (OUT / "results_early_warning.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
