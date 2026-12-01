"""'take down the king' dynamics and natural-oligopoly mechanisms."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.optimize import minimize_scalar

import launch_dates
from common import PROCESSED, RAW

OUT = PROCESSED / "analysis"
DELTA = 0.90


def tullock_S(n, I, V=1.0):
    return (V * (n - 1) + np.sqrt(V ** 2 * (n - 1) ** 2 + 4 * n * V * I)) / (2 * n)


def entrant_outcome(n, I, V):
    S = tullock_S(n, I, V)
    x = max((S - I) / n, 0.0)
    S = S if x > 0 else I
    share = x / S if S > 0 else 0.0
    return {"x": x, "share": share, "profit": V * share - x, "total": n * x, "inc_share": I / S}


def stackelberg(n, I0, V):
    """Incumbent chooses defensive spending y (leader), entrants play Tullock given I0 + y."""
    def neg(y):
        o = entrant_outcome(n, I0 + y, V)
        return -(V * o["inc_share"] - y)
    r = minimize_scalar(neg, bounds=(0, V), method="bounded")
    y = float(r.x)
    o = entrant_outcome(n, I0 + y, V)
    o["y"] = y
    return o


def main() -> None:
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    act = act[act["month"] <= "2026-10-01"]
    cls = pd.read_csv(OUT / "classification.csv").set_index("appid")
    ls = set(cls.index[cls["label"].isin(["A", "B", "proxy"])])
    ld = launch_dates.get()
    names = cls["name"]
    res = {}

    L = act[act["app_id"].isin(ls) & (act["month"] >= "2013-01-01")].copy()
    L["rank"] = L.groupby("month")["avg_players"].rank(ascending=False, method="first")
    months = sorted(L["month"].unique())
    persist = {}
    for k in (1, 3, 5, 10):
        top = {m: set(g.loc[g["rank"] <= k, "app_id"]) for m, g in L.groupby("month")}
        stay = []
        for i, m in enumerate(months):
            if i + 12 >= len(months):
                break
            a, b = top[m], top[months[i + 12]]
            stay.append(len(a & b) / k)
        s = float(np.mean(stay))
        persist[k] = {"annual_persistence": s, "expected_tenure_years": 1 / (1 - s) if s < 1 else None,
                      "M_prize_multiplier": 1 / (1 - DELTA * s)}
    res["persistence"] = persist
    N = act[~act["app_id"].isin(ls) & (act["month"] >= "2013-01-01")].copy()
    N["rank"] = N.groupby("month")["avg_players"].rank(ascending=False, method="first")
    pn = {}
    for k in (1, 3, 5, 10):
        top = {m: set(g.loc[g["rank"] <= k, "app_id"]) for m, g in N.groupby("month")}
        mm = sorted(top)
        pn[k] = float(np.mean([len(top[mm[i]] & top[mm[i + 12]]) / k for i in range(len(mm) - 12)]))
    res["persistence_nonLS"] = pn
    deth = {}
    for k in (5, 10):
        held = L[L["rank"] <= k].groupby("app_id")["month"].agg(["count", "min"])
        held["launch"] = held.index.map(ld)
        new = held[(held["launch"] >= "2018-01-01") & (held["count"] >= 6)].sort_values("min")
        deth[k] = [{"name": str(names.get(a, a)), "first_month": str(r["min"])[:7], "months": int(r["count"])}
                   for a, r in new.iterrows()]
        Lk = L[L["rank"] <= k].copy()
        Lk["new"] = Lk["app_id"].map(ld) >= "2018-01-01"
        res[f"new_share_top{k}_by_year"] = Lk.groupby(Lk["month"].dt.year)["new"].mean().round(3).to_dict()
    res["dethroners"] = deth
    ev = pd.read_csv(OUT / "es_aggregate_panel.csv")
    ev_ls = ev[ev["ls"]]["event"].unique()
    for k in (5, 10):
        hit = 0
        for a in ev_ls:
            l0 = ld.get(a)
            g = L[(L["app_id"] == a) & (L["month"] <= l0 + pd.DateOffset(months=24))]
            hit += int((g["rank"] <= k).any())
        res[f"p_big_ls_reaches_top{k}"] = hit / len(ev_ls)
    res["n_big_ls"] = int(len(ev_ls))

    n = 8.97
    I0 = 0.637
    s10 = persist[10]["annual_persistence"]
    M = 1 / (1 - DELTA * s10)
    rows = []
    for Mv in (1.0, 2.0, 3.0, M, 6.0, 8.0):
        st = entrant_outcome(n, I0, Mv)
        dfn = stackelberg(n, I0, Mv)
        rows.append({"M": Mv, "entrant_total_spend_xV": st["total"], "spend_share_of_prize": st["total"] / Mv,
                     "profit_each_xV": st["profit"], "profit_each_defended_xV": dfn["profit"],
                     "defense_spend_xV": dfn["y"], "entrant_total_spend_defended_xV": dfn["total"]})
    dyn = pd.DataFrame(rows)
    dyn.to_csv(OUT / "dyn_contest.csv", index=False)
    res["dynamic"] = {"M_top10": M, "s_top10": s10, "delta": DELTA,
                      "static": rows[0], "dynamic_at_M": [r for r in rows if abs(r["M"] - M) < 1e-9][0]}
    P = act.pivot(index="app_id", columns="month", values="avg_players").fillna(0.0)
    rows = []
    for y in range(2015, 2026):
        t0, t1 = pd.Timestamp(f"{y}-10-01"), pd.Timestamp(f"{y + 1}-10-01")
        if t1 not in P.columns:
            continue
        q0, q1 = P[t0], P[t1]
        age = (t0 - P.index.map(ld)).days / 365.25
        ok = (q0 >= 100) & (pd.Series(age, index=P.index) >= 2)
        for a in P.index[ok]:
            rows.append({"app": a, "year": y, "lq": np.log(q0[a]), "g": np.log(q1[a] + 1) - np.log(q0[a] + 1),
                         "ls": int(a in ls)})
    G = pd.DataFrame(rows)
    m = smf.ols("g ~ lq * ls + C(year)", data=G).fit(cov_type="cluster", cov_kwds={"groups": G["app"]})
    res["gibrat"] = {k: {"coef": float(m.params[k]), "se": float(m.bse[k]), "p": float(m.pvalues[k])}
                     for k in ("lq", "ls", "lq:ls")}
    res["gibrat"]["n_obs"] = int(m.nobs)
    for grp, d in G.groupby("ls"):
        mm = smf.ols("g ~ lq + C(year)", data=d).fit(cov_type="cluster", cov_kwds={"groups": d["app"]})
        res["gibrat"][f"slope_{'LS' if grp else 'noLS'}"] = {"coef": float(mm.params["lq"]), "se": float(mm.bse["lq"])}

    names_t = {int(d["tagid"]): d["name"] for d in json.loads((RAW / "steam_tags" / "populartags_english.json").read_text(encoding="utf-8"))}
    fr = pd.read_parquet(PROCESSED / "frame.parquet")[["appid", "tagids"]]
    tags = fr.set_index("appid")["tagids"].fillna("").str.split("|").apply(lambda xs: [names_t.get(int(x)) for x in xs if x.isdigit() and int(x) in names_t])
    si = pd.read_parquet(PROCESSED / "service_index.parquet").set_index("appid")
    d25 = act[(act["month"] >= "2025-01-01") & (act["month"] <= "2025-12-01")].groupby("app_id")["avg_players"].mean()
    D = pd.DataFrame({"appid": d25.index, "q": d25.values})
    D = D[D["q"] >= 10]
    D["online"] = D["appid"].map(si["online"]).fillna(False).astype(bool)
    D["tags"] = D["appid"].map(tags)
    D = D.dropna(subset=["tags"]).explode("tags").dropna(subset=["tags"])
    trows = []
    for t, g in D.groupby("tags"):
        if len(g) < 20:
            continue
        sh = g["q"] / g["q"].sum()
        trows.append({"tag": t, "n_games": len(g), "demand": g["q"].sum(), "hhi": float((sh ** 2).sum() * 10000),
                      "top1": float(sh.max()), "online_share": float(g.loc[g["online"], "q"].sum() / g["q"].sum())})
    T = pd.DataFrame(trows)
    T.to_csv(OUT / "dyn_tag_concentration.csv", index=False)
    mt = smf.ols("np.log(hhi) ~ online_share + np.log(n_games) + np.log(demand)", data=T).fit(cov_type="HC1")
    m1 = smf.ols("top1 ~ online_share + np.log(n_games) + np.log(demand)", data=T).fit(cov_type="HC1")
    res["tag_concentration"] = {"n_tags": len(T),
                                "log_hhi_online": {"coef": float(mt.params["online_share"]), "se": float(mt.bse["online_share"]), "p": float(mt.pvalues["online_share"])},
                                "top1_online": {"coef": float(m1.params["online_share"]), "se": float(m1.bse["online_share"]), "p": float(m1.pvalues["online_share"])}}
    (OUT / "results_dynamics.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps(res, indent=1, default=float))
    print(dyn.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
