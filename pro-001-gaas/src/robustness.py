"""Robustness of the main results."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

import launch_dates
from common import PROCESSED
from labels import CORE_A, EXTENDED_B

OUT = PROCESSED / "analysis"
LAST = pd.Timestamp("2026-10-01")
RNG = np.random.default_rng(5)


def wq(x, w, q):
    o = np.argsort(x)
    cw = np.cumsum(w[o]) / w.sum()
    return float(x[o][np.searchsorted(cw, q)])


def series_table():
    """Weighted launch sample with monthly series (from the activity table; zeros if no record)."""
    pop = pd.read_csv(PROCESSED / "population2.csv")
    sel = pop[pop["selected"]].copy()
    ld = launch_dates.get()
    sel["launch"] = sel["appid"].map(ld)
    sel = sel[sel["launch"].between("2018-01-01", "2025-12-31")]
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    act = act[act["month"] <= LAST]
    by = {a: g.set_index("month")["avg_players"] for a, g in act[act["app_id"].isin(sel["appid"])].groupby("app_id")}
    rows = []
    for r in sel.itertuples():
        m0 = r.launch.to_period("M").to_timestamp()
        idx = pd.date_range(m0, LAST, freq="MS")
        s = by.get(r.appid)
        v = s.reindex(idx).fillna(0.0).values if s is not None else np.zeros(len(idx))
        rows.append({"appid": r.appid, "w": 1 / r.sampling_prob, "stratum": r.stratum, "year": m0.year, "v": v})
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    si = pd.read_parquet(PROCESSED / "service_index.parquet").set_index("appid")
    cls = pd.read_csv(OUT / "classification.csv").set_index("appid")
    curated = set(CORE_A) | set(EXTENDED_B)
    T = series_table()
    T["online"] = T["appid"].map(si["online"]).fillna(False).astype(bool)
    T["f2p"] = T["appid"].map(si["f2p"]).fillna(False).astype(bool)
    T["ls_algo"] = T["appid"].map(si["ls_algo"]).fillna(False).astype(bool)
    T["index"] = T["appid"].map(si["index"]).fillna(0)
    cw = pd.read_csv(OUT / "cohort_weighted.csv").set_index("appid")
    T["ls_cur"] = T["appid"].map(cw["ls"]).fillna(False).astype(bool) | T["appid"].isin(curated)
    T["base"] = T["v"].apply(lambda v: v[:3].max())
    T["m12"] = T["v"].apply(lambda v: v[12] if len(v) > 12 else np.nan)
    res: dict = {"n_launch_sample": len(T), "est_launches": float(T["w"].sum())}

    pos = T[T["base"] > 0]
    q95 = wq(T["base"].values, T["w"].values, 0.95)
    q99 = wq(T["base"].values, T["w"].values, 0.99)
    res["quantiles"] = {"p95_base": q95, "p99_base": q99}
    grid = []
    defs = {"LS (curada)": "ls_cur", "LS (algorítmica)": "ls_algo"}
    for thr_name, thr in (("500", 500), ("1.000", 1000), ("2.500", 2500), ("p95 (" + f"{q95:,.0f}".replace(",", ".") + ")", q95),
                          ("p99 (" + f"{q99:,.0f}".replace(",", ".") + ")", q99)):
        for dname, col in defs.items():
            for grp, mask in ((dname, T[col]), ("Online no LS", T["online"] & ~T[col]), ("Resto", ~T["online"] & ~T[col])):
                g = T[mask]
                g12 = g[g["m12"].notna()]
                reach = (g["w"] * (g["base"] >= thr)).sum() / g["w"].sum()
                alive = (g12["w"] * (g12["m12"] >= thr)).sum() / g12["w"].sum()
                big = g[g["base"] >= thr]
                surv = {}
                for d in (0.10, 0.20, 0.30):
                    dur, ev = [], []
                    for v, b in zip(big["v"], big["base"]):
                        rel = v / b
                        below = np.where((rel < d) & (np.arange(len(rel)) >= 3))[0]
                        dur.append(below[0] if len(below) else len(v) - 1)
                        ev.append(len(below) > 0)
                    if len(big) >= 10:
                        km = KaplanMeierFitter().fit(dur, ev, weights=big["w"])
                        surv[d] = float(km.predict(12))
                    else:
                        surv[d] = np.nan
                grid.append({"threshold": thr_name, "definition": dname, "group": grp, "n_traction": len(big),
                             "reach": reach, "alive12": alive, "S12_d10": surv[0.10], "S12_d20": surv[0.20], "S12_d30": surv[0.30]})
    grid = pd.DataFrame(grid).drop_duplicates(["threshold", "group"], keep="first") if False else pd.DataFrame(grid)
    grid.to_csv(OUT / "robust_grid.csv", index=False)

    big = T[T["base"] >= 1000].copy()
    dur, ev = [], []
    for v, b in zip(big["v"], big["base"]):
        rel = v / b
        below = np.where((rel < 0.2) & (np.arange(len(rel)) >= 3))[0]
        dur.append(max(below[0] if len(below) else len(v) - 1, 1))
        ev.append(int(len(below) > 0))
    big["dur"], big["ev"] = dur, ev
    big["logbase"] = np.log(big["base"])
    cox = {}
    for name, col in (("curada", "ls_cur"), ("algorítmica", "ls_algo"), ("índice continuo (0-4)", "index")):
        X = big[["dur", "ev", "w", "logbase", "online", "f2p", "year"]].copy()
        X["ls"] = big[col].astype(float)
        X[["online", "f2p"]] = X[["online", "f2p"]].astype(float)
        X["year"] = X["year"] - 2018
        if col == "index":
            X = X.drop(columns=["online"])
        cph = CoxPHFitter(penalizer=0.01).fit(X, duration_col="dur", event_col="ev", weights_col="w", robust=True)
        s = cph.summary.loc["ls"]
        cox[name] = {"hr": float(s["exp(coef)"]), "lo": float(s["exp(coef) lower 95%"]), "hi": float(s["exp(coef) upper 95%"]),
                     "p": float(s["p"]), "n": int(len(X)), "hr_logbase": float(cph.summary.loc["logbase", "exp(coef)"])}
    res["cox"] = cox

    L = T[(T["base"] >= 1000) & (T["v"].apply(len) >= 24)].copy()
    M = np.vstack([v[:24] / max(v[:24].max(), 1) for v in L["v"]])
    sil = {}
    for k in range(3, 7):
        km = KMeans(n_clusters=k, n_init=20, random_state=0).fit(M)
        sil[k] = float(silhouette_score(M, km.labels_))
    kbest = max(sil, key=sil.get)
    km = KMeans(n_clusters=kbest, n_init=50, random_state=0).fit(M)
    L["cluster"] = km.labels_
    cent = pd.DataFrame(km.cluster_centers_, columns=[f"m{i}" for i in range(24)])
    cent["cluster"] = range(kbest)
    names = {}
    for c in range(kbest):
        x = km.cluster_centers_[c]
        pk = int(np.argmax(x))
        hl = next((i for i in range(pk, 24) if x[i] < 0.5 * x[pk]), None)
        if pk >= 6:
            names[c] = "crecimiento tardío"
        elif hl is None:
            names[c] = "meseta (no cae a la mitad en 2 años)"
        else:
            names[c] = f"pico en el mes {pk} y caída a la mitad en {hl - pk} mes" + ("es" if hl - pk > 1 else "")
    cent["name"] = cent["cluster"].map(names)
    L["name"] = L["cluster"].map(names)
    tab = []
    for c in range(kbest):
        g = L[L["cluster"] == c]
        tab.append({"cluster": c, "name": names[c], "n": len(g), "w_share_all": float(g["w"].sum() / L["w"].sum()),
                    "share_of_LS_cur": float(g.loc[g["ls_cur"], "w"].sum() / L.loc[L["ls_cur"], "w"].sum()),
                    "share_of_LS_algo": float(g.loc[g["ls_algo"], "w"].sum() / L.loc[L["ls_algo"], "w"].sum()),
                    "share_of_nonLS": float(g.loc[~g["ls_cur"], "w"].sum() / L.loc[~L["ls_cur"], "w"].sum()),
                    "late_level": float(km.cluster_centers_[c][18:24].mean())})
    tab = pd.DataFrame(tab).sort_values("late_level", ascending=False)
    tab.to_csv(OUT / "robust_archetypes.csv", index=False)
    cent.to_csv(OUT / "robust_archetype_centroids.csv", index=False)
    res["archetypes"] = {"k": kbest, "silhouette": sil, "n": len(L)}
    km4 = KMeans(n_clusters=4, n_init=50, random_state=0).fit(M)
    late4 = km4.cluster_centers_[:, 18:24].mean(axis=1)
    peak4 = km4.cluster_centers_.argmax(axis=1)
    top = int(np.argmax(late4))
    lab4 = pd.Series(km4.labels_, index=L.index)
    res["archetypes"]["k4"] = {"late_levels": late4.round(3).tolist(), "peak_months": peak4.tolist(),
                               "ls_share_in_most_sustained": float(L.loc[(lab4 == top) & L["ls_cur"], "w"].sum() / L.loc[lab4 == top, "w"].sum()),
                               "ls_share_overall": float(L.loc[L["ls_cur"], "w"].sum() / L["w"].sum())}
    L["alive_fixed"] = [v[12] >= 0.2 * b for v, b in zip(L["v"], L["base"])]
    res["archetypes"]["alive_fixed_by_cluster"] = L.groupby("name")["alive_fixed"].mean().round(3).to_dict()

    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    ld = launch_dates.get()
    mass = {}
    for name, ids in (("curada (A+B+regla)", set(cls.index[cls["label"].isin(["A", "B", "proxy"])])),
                      ("algorítmica ex ante", set(si.index[si["ls_algo"]])),
                      ("operativa (actualizaciones)", set(si.index[si["ls_ops_or_algo"].astype(bool)]))):
        out = {}
        for m in ("2018-10-01", "2026-10-01"):
            g = act[act["month"] == m]
            tot = g["avg_players"].sum()
            ls = g[g["app_id"].isin(ids)]
            out[m[:4]] = {"ls_players": float(ls["avg_players"].sum()), "share": float(ls["avg_players"].sum() / tot)}
        g = act[(act["month"] == "2026-10-01") & act["app_id"].isin(ids)]
        out["pre2018_share_2026"] = float(g.loc[g["app_id"].map(ld) < "2018-01-01", "avg_players"].sum() / g["avg_players"].sum())
        mass[name] = out
    res["mass_by_definition"] = mass

    T["reach"] = (T["base"] >= 1000).astype(float)
    ney = []
    popn = pd.read_csv(PROCESSED / "population2.csv").groupby("stratum").size()
    for st, g in T.groupby("stratum"):
        sd = float(g["reach"].std(ddof=1)) if len(g) > 1 else 0.0
        ney.append({"stratum": st, "N": int(popn.get(st, 0)), "n": len(g), "S": sd})
    ney = pd.DataFrame(ney)
    tot_n = ney["n"].sum()
    ney["n_neyman"] = tot_n * ney["N"] * ney["S"] / (ney["N"] * ney["S"]).sum()
    ney["n_proportional"] = tot_n * ney["N"] / ney["N"].sum()
    v_act = ((ney["N"] ** 2) * ney["S"] ** 2 / ney["n"]).sum()
    v_ney = ((ney["N"] ** 2) * ney["S"] ** 2 / ney["n_neyman"].clip(lower=1)).sum()
    v_prop = ((ney["N"] ** 2) * ney["S"] ** 2 / ney["n_proportional"]).sum()
    ney.to_csv(OUT / "robust_neyman.csv", index=False)
    res["neyman"] = {"var_ratio_actual_vs_neyman": float(v_act / v_ney), "var_ratio_proportional_vs_neyman": float(v_prop / v_ney)}

    (OUT / "results_robustness.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    pd.set_option("display.width", 220)
    print(json.dumps({k: v for k, v in res.items() if k != "mass_by_definition"}, indent=1, default=float))
    print(json.dumps(res["mass_by_definition"], indent=1))
    print(grid.round(3).to_string(index=False))
    print(tab.round(3).to_string(index=False))
    print(ney.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
