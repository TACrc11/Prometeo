"""Does the king defend?"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import PROCESSED, RAW
from event_study import GENERIC, idf_weights, load, select_events, sim, tagsets

OUT = PROCESSED / "analysis"
KS = np.arange(-6, 7)
RNG = np.random.default_rng(3)
MIN_PRE = 10_000


def monthly_counts(idx) -> dict[int, pd.DataFrame]:
    out = {}
    for f in (RAW / "news_full").glob("*.json"):
        j = json.loads(f.read_text(encoding="utf-8"))
        if not j["items"]:
            out[j["appid"]] = pd.DataFrame({"n": 0, "patch": 0}, index=idx)
            continue
        d = pd.DataFrame(j["items"])
        d["month"] = pd.to_datetime(d["date"], unit="s").dt.to_period("M").dt.to_timestamp()
        g = d.groupby("month").agg(n=("date", "size"), patch=("patch", "sum")).reindex(idx).fillna(0)
        out[j["appid"]] = g
    return out


def main() -> None:
    W, meta, cls = load()
    ev = select_events(W, meta, cls)
    cnt = monthly_counts(W.columns)
    tags = tagsets(meta, W.index)
    w_idf = idf_weights({a: t for a, t in tags.items() if t})
    have = set(cnt)
    rows, prow = [], []
    for e in ev.itertuples():
        i0 = e.i0
        if i0 - 6 < 0 or i0 + 6 >= W.shape[1]:
            continue
        pre = W.iloc[:, i0 - 6:i0 - 1].mean(axis=1)
        big = pre.index[(pre >= MIN_PRE)].difference([e.appid])
        big = [a for a in big if a in have and tags.get(a)]
        et = tags.get(e.appid, set())
        if not et:
            continue
        spec = et - GENERIC
        sims = pd.Series({a: sim(et, tags[a], w_idf) for a in big if tags[a] & spec}).sort_values(ascending=False).head(10)
        ctrl = [a for a in big if not (et & tags[a])]
        if len(sims) < 2 or len(ctrl) < 5:
            continue
        cols = [W.columns[i0 + k] for k in KS]

        def rel(a, col):
            y = cnt[a][col].reindex(cols).values
            return y - y[:4].mean()
        def ratio(a):
            q = W.loc[a].values
            return q[i0 + 1:i0 + 4].mean() / max(pre[a], 1)
        c_ratio = np.mean([ratio(a) for a in ctrl])
        c_rel = np.mean([rel(a, "n") for a in ctrl], axis=0)
        c_relp = np.mean([rel(a, "patch") for a in ctrl], axis=0)
        r_rel = np.mean([rel(a, "n") for a in sims.index], axis=0)
        r_relp = np.mean([rel(a, "patch") for a in sims.index], axis=0)
        prow.append({"event": e.appid, "ls": bool(e.ls), "d_n": r_rel - c_rel, "d_patch": r_relp - c_relp})
        for a in sims.index:
            r = rel(a, "n")
            rows.append({"event": e.appid, "ls": bool(e.ls), "rival": a, "sim": sims[a], "lpre": np.log(pre[a]),
                         "step_up": float(r[KS.tolist().index(-1)] + r[KS.tolist().index(0)]) / 2,
                         "base_rate": float(cnt[a]["n"].reindex(cols).values[:4].mean()),
                         "loss": ratio(a) - c_ratio, "entrant_size": e.base / pre[a]})
    R = pd.DataFrame(rows)
    res = {"n_events": len(prow), "n_ls_events": int(sum(p["ls"] for p in prow)), "n_rival_obs": len(R)}
    paths = []
    for grp in ("LS", "No LS", "Todos"):
        P = [p for p in prow if grp == "Todos" or p["ls"] == (grp == "LS")]
        if len(P) < 5:
            continue
        for col in ("d_n", "d_patch"):
            A = np.array([p[col] for p in P])
            bs = np.array([A[RNG.integers(0, len(A), len(A))].mean(0) for _ in range(2000)])
            paths.append(pd.DataFrame({"group": grp, "outcome": col, "k": KS, "mean": A.mean(0),
                                       "lo": np.percentile(bs, 2.5, axis=0), "hi": np.percentile(bs, 97.5, axis=0), "n": len(A)}))
            win = A[:, [KS.tolist().index(-1), KS.tolist().index(0)]].mean(1)
            bw = np.array([win[RNG.integers(0, len(win), len(win))].mean() for _ in range(2000)])
            res[f"{grp}|{col}|k-1..0"] = {"mean": float(win.mean()), "lo": float(np.percentile(bw, 2.5)), "hi": float(np.percentile(bw, 97.5)), "n": len(A)}
            post = A[:, [KS.tolist().index(k) for k in (1, 2, 3)]].mean(1)
            bp = np.array([post[RNG.integers(0, len(post), len(post))].mean() for _ in range(2000)])
            res[f"{grp}|{col}|k1..3"] = {"mean": float(post.mean()), "lo": float(np.percentile(bp, 2.5)), "hi": float(np.percentile(bp, 97.5))}
    pd.concat(paths).to_csv(OUT / "def_paths.csv", index=False)
    R["defends"] = (R["step_up"] >= 1).astype(int)
    res["base_rate_ls_rivals"] = float(R.loc[R["ls"], "base_rate"].mean())
    res["base_rate_all_rivals"] = float(R["base_rate"].mean())
    for grp, d in (("LS", R[R["ls"]]), ("Todos", R)):
        m = smf.ols("loss ~ defends + sim + lpre + np.log(entrant_size)", data=d).fit(cov_type="cluster", cov_kwds={"groups": d["event"]})
        res[f"defense_effect_{grp}"] = {"coef": float(m.params["defends"]), "se": float(m.bse["defends"]), "p": float(m.pvalues["defends"]),
                                        "share_defending": float(d["defends"].mean()), "n": int(m.nobs)}
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    q = act[(act["month"] >= "2023-01-01") & (act["month"] <= "2025-12-01")].groupby("app_id")["avg_players"].mean()
    ls_ids = set(cls.index[cls["label"].isin(["A", "B", "proxy"])])
    rows = []
    for a, g in cnt.items():
        n = g.loc["2023-01-01":"2025-12-01", "n"].sum() / 3
        if a in q.index and q[a] >= 100:
            rows.append({"app": a, "lq": np.log(q[a]), "ln": np.log1p(n), "ls": int(a in ls_ids)})
    C = pd.DataFrame(rows)
    m = smf.ols("ln ~ lq * ls", data=C).fit(cov_type="HC1")
    res["content_scale"] = {"elasticity_noLS": float(m.params["lq"]), "se_noLS": float(m.bse["lq"]),
                            "extra_LS": float(m.params["lq:ls"]), "se_extra_LS": float(m.bse["lq:ls"]),
                            "LS_level": float(m.params["ls"]), "n": int(m.nobs)}
    for grp, d in C.groupby("ls"):
        mm = smf.ols("ln ~ lq", data=d).fit(cov_type="HC1")
        res["content_scale"][f"elasticity_{'LS' if grp else 'noLS_only'}"] = float(mm.params["lq"])
    (OUT / "results_defense.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
