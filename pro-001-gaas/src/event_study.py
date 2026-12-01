"""Event study of big launches - expansion vs substitution vs rebound."""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.seasonal import STL

import launch_dates
from common import PROCESSED
from labels import CORE_A, EXTENDED_B

OUT = PROCESSED / "analysis"
LAST = pd.Timestamp("2026-10-01")
EVENT_MIN = 15_000
RIVAL_MIN = 3_000
K_RIVALS = 25
N_CONTROLS = 150
PRE = (-6, -2)
WIN = list(range(-6, 13))
RNG = np.random.default_rng(11)
GENERIC = {"3859", "19", "21", "597", "492", "9", "599", "1664", "1773"}


def load():
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    act = act[act["month"] <= LAST]
    W = act.pivot(index="app_id", columns="month", values="avg_players")
    idx = pd.date_range("2012-07-01", LAST, freq="MS")
    W = W.reindex(columns=idx).fillna(0.0)
    fr = pd.read_parquet(PROCESSED / "frame.parquet")[["appid", "name", "release_dt", "tagids"]]
    hf = pd.read_parquet(PROCESSED / "hf_meta.parquet")[["appid", "name", "release_dt"]].rename(
        columns={"name": "hn", "release_dt": "hd"})
    meta = fr.merge(hf, on="appid", how="outer")
    meta["name"] = meta["name"].fillna(meta["hn"])
    meta["release_dt"] = meta["release_dt"].fillna(meta["hd"])
    meta["release_dt"] = meta["appid"].map(launch_dates.get()).fillna(meta["release_dt"])
    meta = meta.set_index("appid")
    cls = pd.read_csv(OUT / "classification.csv").set_index("appid")
    return W, meta, cls


def tagsets(meta: pd.DataFrame, apps) -> dict[int, set[str]]:
    out = {}
    for a in apps:
        s = meta["tagids"].get(a)
        out[a] = {t for t in str(s).split("|") if t and t != "nan"} if isinstance(s, str) else set()
    return out


def select_events(W, meta, cls):
    ls_ids = set(cls.index[cls["label"].isin(["A", "B", "proxy"])])
    rows = []
    for a in W.index:
        rd = meta["release_dt"].get(a)
        if pd.isna(rd) or rd < pd.Timestamp("2019-06-01") or rd > pd.Timestamp("2025-04-30"):
            continue
        m0 = rd.to_period("M").to_timestamp()
        i0 = W.columns.get_loc(m0)
        base = W.loc[a].iloc[i0:i0 + 3].max()
        if base >= EVENT_MIN:
            pre = W.loc[a].iloc[max(i0 - 6, 0):max(i0 - 1, 0)].mean() if i0 > 1 else 0.0
            rows.append({"appid": a, "name": meta["name"].get(a), "m0": m0, "base": base,
                         "ls": a in ls_ids, "i0": i0, "pre_ratio": pre / base})
    ev = pd.DataFrame(rows).sort_values("m0").reset_index(drop=True)
    N_PRE_EXCLUDED[0] = int((ev["pre_ratio"] > 0.10).sum())
    ev = ev[ev["pre_ratio"] <= 0.10].reset_index(drop=True)
    ev["successor"] = franchise_successor(ev, W, meta)
    return ev


N_PRE_EXCLUDED = [0]
GENERIC_NAME = {"the", "and", "edition", "game", "games", "online", "remastered", "enhanced", "definitive",
                "super", "world", "dark", "star", "dead", "last", "new", "tom", "clancy", "clancys", "sid",
                "meier", "meiers", "lego", "marvel", "marvels", "disney", "untitled", "project", "simulator"}


def _key(name) -> str | None:
    import unicodedata
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    toks = [t for t in re.findall(r"[a-z0-9]+", s) if len(t) >= 4 and t not in GENERIC_NAME and not t.isdigit()]
    return toks[0] if toks else None


def franchise_successor(ev, W, meta) -> list[bool]:
    """True if another game of the same franchise (same first meaningful name token) had >= RIVAL_MIN players just before the launch."""
    names = meta["name"].reindex(W.index)
    keys = names.map(_key)
    out = []
    for r in ev.itertuples():
        k = _key(r.name)
        if not k:
            out.append(False)
            continue
        same = keys.index[(keys == k) & (keys.index != r.appid)]
        if len(same) == 0:
            out.append(False)
            continue
        pre = W.loc[same].iloc[:, max(r.i0 - 6, 0):max(r.i0 - 1, 1)].mean(axis=1)
        out.append(bool((pre >= RIVAL_MIN).any()))
    return out


def seasonal_component(W):
    tot = np.log(W.sum(axis=0).clip(lower=1))
    tot = tot[tot.index >= "2014-01-01"]
    stl = STL(tot, period=12, robust=True).fit()
    return stl.seasonal.reindex(W.columns).fillna(0.0)


def dist_lag(df: pd.DataFrame, y: str, x: str, lags: int = 4):
    """Within-event distributed-lag OLS: y_k = a_e + sum_l g_l * x_{k-l}; SEs clustered by event."""
    d = df.copy()
    for l in range(lags):
        d[f"x{l}"] = d.groupby("event")[x].shift(l).fillna(0.0)
    cols = [f"x{l}" for l in range(lags)]
    dm = d[[y] + cols].groupby(d["event"]).transform(lambda v: v - v.mean())
    m = sm.OLS(dm[y], dm[cols]).fit(cov_type="cluster", cov_kwds={"groups": d["event"].values})
    cov = m.cov_params().values
    cum, cum_se = [], []
    for h in range(lags):
        v = np.zeros(lags); v[: h + 1] = 1
        cum.append(float(v @ m.params.values)); cum_se.append(float(np.sqrt(v @ cov @ v)))
    return {"coef": [float(c) for c in m.params.values], "se": [float(c) for c in m.bse.values],
            "p": [float(c) for c in m.pvalues.values], "cum": cum, "cum_se": cum_se,
            "n_obs": int(m.nobs), "n_events": int(d["event"].nunique())}


def aggregate_panel(W, ev, S):
    """Event-month panel of first differences: d(T_ex, seasonally adjusted) vs d(Q_event), k=-6..12."""
    total = W.sum(axis=0)
    rows = []
    for r in ev.itertuples():
        i0 = r.i0
        if i0 + 12 >= W.shape[1] or i0 - 7 < 24:
            continue
        ks = np.arange(-7, 13)
        cols = i0 + ks
        q = W.loc[r.appid].values[cols]
        tex_sa = (total.values[cols] - q) * np.exp(-S.values[cols])
        for j in range(1, len(ks)):
            rows.append({"event": r.appid, "ls": r.ls, "k": int(ks[j]), "dT": tex_sa[j] - tex_sa[j - 1],
                         "dQ": q[j] - q[j - 1]})
    return pd.DataFrame(rows)


def idf_weights(tags: dict[int, set[str]]):
    n = len(tags)
    cnt = {}
    for s in tags.values():
        for t in s:
            cnt[t] = cnt.get(t, 0) + 1
    return {t: np.log(n / c) for t, c in cnt.items()}


def sim(a: set[str], b: set[str], w) -> float:
    if not a or not b:
        return 0.0
    inter = sum(w.get(t, 0) for t in a & b)
    uni = sum(w.get(t, 0) for t in a | b)
    return inter / uni if uni else 0.0


def did(W, ev, meta, S):
    ks = np.array(WIN)
    tags = tagsets(meta, W.index)
    w = idf_weights({a: s for a, s in tags.items() if s})
    pre_mask = (ks >= PRE[0]) & (ks <= PRE[1])
    recs, per_event = [], {}
    for r in ev.itertuples():
        i0 = r.i0
        if i0 + 12 >= W.shape[1] or i0 - 6 < 0:
            continue
        cols = i0 + ks
        block = W.iloc[:, cols].copy()
        block.columns = ks
        pre_mean = block.loc[:, pre_mask].mean(axis=1)
        cand = pre_mean[(pre_mean >= RIVAL_MIN) & (block[-6] > 0)].index.difference([r.appid])
        et = tags[r.appid]
        if not et:
            continue
        sims = pd.Series({a: sim(et, tags[a], w) for a in cand if tags[a]})
        shared = pd.Series({a: len((et & tags[a]) - GENERIC) for a in sims.index})
        riv = sims[(shared >= 2)].nlargest(K_RIVALS).index
        ctrl_pool = [a for a in sims.index if not (et & tags[a]) and "3859" not in tags[a]]
        if len(riv) < 8 or len(ctrl_pool) < 30:
            continue
        ctrl = RNG.choice(ctrl_pool, size=min(N_CONTROLS, len(ctrl_pool)), replace=False)

        def ratio(group):
            pre_sum = pre_mean.loc[group].sum()
            return block.loc[group].sum(axis=0).values / pre_sum, pre_sum

        R, preR = ratio(list(riv))
        C, preC = ratio(list(ctrl))
        Q = block.loc[r.appid].values
        D = R - C
        per_event[r.appid] = {"k": ks, "D": D, "R": R, "C": C, "Q": Q, "preR": preR,
                              "lost": preR * D, "n_riv": len(riv)}
        recs.append({"appid": r.appid, "name": r.name, "ls": r.ls, "base": r.base, "n_rivals": len(riv),
                     "rivals_example": ", ".join(str(meta["name"].get(a))[:22] for a in riv[:3])})
    return pd.DataFrame(recs), per_event


def boot_ratio(num: np.ndarray, den: np.ndarray, reps=2000):
    """Ratio of sums over events with bootstrap CI. num/den: (events, k)."""
    n = num.shape[0]
    est = num.sum(0) / den.sum(0)
    bs = []
    for _ in range(reps):
        ix = RNG.integers(0, n, n)
        bs.append(num[ix].sum(0) / den[ix].sum(0))
    bs = np.array(bs)
    return est, np.percentile(bs, 2.5, axis=0), np.percentile(bs, 97.5, axis=0)


def did_matched(W, ev, meta, shift: int = 0, n_match: int = 5):
    """Similarity-weighted rivals (no top-K cut) + trajectory-matched controls."""
    ks = np.arange(-12, 13)
    tags = tagsets(meta, W.index)
    w_idf = idf_weights({a: t for a, t in tags.items() if t})
    out = {}
    for r in ev.itertuples():
        i0 = r.i0 + shift
        if i0 - 12 < 0 or i0 + 12 >= W.shape[1]:
            continue
        block = W.iloc[:, i0 + ks].copy()
        block.columns = ks
        pre = block.loc[:, (ks >= -12) & (ks <= -2)]
        pre_mean = pre.mean(axis=1)
        ok = (pre_mean >= RIVAL_MIN) & (pre.min(axis=1) > 0)
        cand = pre_mean.index[ok].difference([r.appid])
        et = tags.get(r.appid, set())
        if not et:
            continue
        spec = et - GENERIC
        sims = pd.Series({a: sim(et, tags[a], w_idf) for a in cand if tags[a] & spec})
        sims = sims[sims > 0]
        ctrl = [a for a in cand if tags[a] and not (et & tags[a]) and "3859" not in tags[a]]
        if len(sims) < 10 or len(ctrl) < 50:
            continue
        norm = block.div(pre_mean, axis=0)
        Rn = norm.loc[sims.index]
        Cn = norm.loc[ctrl]
        pre_cols = [k for k in ks if -12 <= k <= -2]
        dist = ((Rn[pre_cols].values[:, None, :] - Cn[pre_cols].values[None, :, :]) ** 2).sum(axis=2)
        nn_idx = np.argsort(dist, axis=1)[:, :n_match]
        cf = Cn.values[nn_idx].mean(axis=1)
        eff = Rn.values - cf
        wt = sims.values * pre_mean.loc[sims.index].values
        D = (wt[:, None] * eff).sum(axis=0) / wt.sum()
        Q = W.loc[r.appid].values[i0 + ks] if shift == 0 else W.loc[r.appid].values[r.i0 + ks]
        out[r.appid] = {"k": ks, "D": D, "s": Q / wt.sum(), "n_rivals": len(sims), "ls": bool(r.ls)}
    return out


def matched_summary(pe: dict, label: str):
    ks = np.arange(-12, 13)
    ids = list(pe)
    D = np.array([pe[a]["D"] for a in ids])
    bs = np.array([D[RNG.integers(0, len(ids), len(ids))].mean(0) for _ in range(2000)])
    path = pd.DataFrame({"set": label, "k": ks, "D": D.mean(0), "lo": np.percentile(bs, 2.5, axis=0),
                         "hi": np.percentile(bs, 97.5, axis=0), "n_events": len(ids)})
    rows = []
    for a in ids:
        for i, k in enumerate(ks):
            rows.append({"event": a, "k": int(k), "D": pe[a]["D"][i], "sz": pe[a]["s"][i] if k >= 0 else 0.0})
    reg = dist_lag(pd.DataFrame(rows), "D", "sz")
    return path, reg


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    W, meta, cls = load()
    ev = select_events(W, meta, cls)
    S = seasonal_component(W)
    evm = ev.set_index("appid")
    out = {"n_events_candidate": len(ev), "n_ls": int(ev["ls"].sum()), "n_nonls": int((~ev["ls"]).sum()),
           "event_min": EVENT_MIN}

    panel = aggregate_panel(W, ev, S)
    panel.to_csv(OUT / "es_aggregate_panel.csv", index=False)
    out["aggregate"] = {}
    for grp, flag in (("LS", True), ("No LS", False)):
        d = panel[panel["ls"] == flag]
        out["aggregate"][grp] = dist_lag(d, "dT", "dQ")

    info = []
    for r in ev.itertuples():
        q = W.loc[r.appid].values
        if r.i0 + 12 >= len(q):
            continue
        peak, late = q[r.i0 + 1:r.i0 + 4].max(), q[r.i0 + 10:r.i0 + 13].mean()
        info.append({"event": r.appid, "keep": (late / peak) >= 0.5 if peak else False,
                     "big": r.base >= 100_000, "succ": bool(r.successor)})
    info = pd.DataFrame(info).set_index("event")
    hp = panel.join(info, on="event", how="inner")
    groups = {
        "Todos": hp, "LS": hp[hp.ls], "No LS": hp[~hp.ls],
        "Sin sucesores de franquicia": hp[~hp.succ], "LS sin sucesores": hp[hp.ls & ~hp.succ],
        "Sucesores de franquicia": hp[hp.succ],
        "Grandes (base >= 100.000)": hp[hp.big], "Base 15.000-100.000": hp[~hp.big],
        "Conservan >= 50% del pico": hp[hp.keep], "Pierden > 50% del pico": hp[~hp.keep],
        "LS que conservan": hp[hp.ls & hp.keep], "LS que se apagan": hp[hp.ls & ~hp.keep],
    }
    het = {}
    for name, d in groups.items():
        n = int(d["event"].nunique())
        if n < 8:
            het[name] = {"n_events": n}
            continue
        r_ = dist_lag(d, "dT", "dQ")
        het[name] = {"n_events": n, "same": r_["coef"][0], "same_se": r_["se"][0],
                     "cum3": r_["cum"][3], "cum3_se": r_["cum_se"][3]}
    out["aggregate_het"] = het
    out["n_successors"] = int(ev["successor"].sum())
    out["successor_names"] = ev.loc[ev["successor"], "name"].astype(str).tolist()
    out["n_excluded_preactivity"] = N_PRE_EXCLUDED[0]

    meta_ev, pe = did(W, ev, meta, S)
    meta_ev.to_csv(OUT / "es_events.csv", index=False)
    ks = np.array(WIN)
    did_rows = []
    sets = {"LS": [a for a in pe if evm.loc[a, "ls"]], "No LS": [a for a in pe if not evm.loc[a, "ls"]]}
    for grp, ids in sets.items():
        if len(ids) < 3:
            continue
        D = np.array([pe[a]["D"] for a in ids])
        Q = np.array([pe[a]["Q"] for a in ids])
        lost = np.array([pe[a]["lost"] for a in ids])
        Dm = D.mean(0)
        bs = np.array([D[RNG.integers(0, len(ids), len(ids))].mean(0) for _ in range(2000)])
        for i, k in enumerate(ks):
            did_rows.append({"group": grp, "k": int(k), "n_events": len(ids), "D_mean": Dm[i],
                             "D_lo": np.percentile(bs[:, i], 2.5), "D_hi": np.percentile(bs[:, i], 97.5),
                             "lost_mean": lost[:, i].mean(), "Q_mean": Q[:, i].mean()})
    pd.DataFrame(did_rows).to_csv(OUT / "es_did.csv", index=False)

    out["rival_lag"] = {}
    for grp, ids in sets.items():
        rows = []
        for a in ids:
            e = pe[a]
            size = e["Q"] / e["preR"]
            for i, k in enumerate(ks):
                rows.append({"event": a, "k": int(k), "D": e["D"][i], "s": size[i]})
        reg = pd.DataFrame(rows)
        reg["ds"] = reg.groupby("event")["s"].diff().fillna(0.0)
        out["rival_lag"][grp] = dist_lag(reg.assign(sz=reg["s"]), "D", "sz")

    pers = []
    i_k = {k: i for i, k in enumerate(ks)}
    for a in sets["LS"] + sets["No LS"]:
        e = pe[a]
        q_peak = e["Q"][[i_k[k] for k in (1, 2, 3)]].max()
        q_late = e["Q"][[i_k[k] for k in (10, 11, 12)]].mean()
        pers.append({"appid": a, "name": evm.loc[a, "name"], "ls": bool(evm.loc[a, "ls"]),
                     "retained": q_late / q_peak if q_peak else np.nan,
                     "D_pre": e["D"][[i_k[k] for k in (-3, -2, -1)]].mean(),
                     "D_early": e["D"][[i_k[k] for k in (0, 1, 2, 3)]].mean(),
                     "D_late": e["D"][[i_k[k] for k in (10, 11, 12)]].mean(), "Q_peak": q_peak,
                     "rel_size": q_peak / e["preR"]})
    pers = pd.DataFrame(pers)
    pers["grp"] = np.where(pers["retained"] >= 0.5, "conserva", "pierde")
    pers.to_csv(OUT / "es_persistence.csv", index=False)
    summ = {}
    for (g, ls), d in pers.groupby(["grp", "ls"]):
        boots = [d["D_late"].sample(len(d), replace=True, random_state=r).mean() for r in range(1000)]
        key = f"{'LS' if ls else 'No LS'}|{g}"
        summ[key] = {"n": int(len(d)), "D_pre": float(d["D_pre"].mean()), "D_early": float(d["D_early"].mean()),
                     "D_late": float(d["D_late"].mean()), "D_late_lo": float(np.percentile(boots, 2.5)),
                     "D_late_hi": float(np.percentile(boots, 97.5)), "retained_mean": float(d["retained"].mean())}
    out["persistence"] = summ
    out["matched"] = {}
    paths = []
    for lab, shift in (("real", 0), ("placebo -12m", -12)):
        pm = did_matched(W, ev, meta, shift=shift)
        for grp in ("LS", "No LS"):
            sub = {a: v for a, v in pm.items() if v["ls"] == (grp == "LS")}
            if len(sub) < 8:
                continue
            path, reg = matched_summary(sub, f"{grp} | {lab}")
            paths.append(path)
            out["matched"][f"{grp} | {lab}"] = {"n_events": len(sub), "coef": reg["coef"], "se": reg["se"], "p": reg["p"],
                                                "cum": reg["cum"], "cum_se": reg["cum_se"],
                                                "median_rivals": float(np.median([v["n_rivals"] for v in sub.values()]))}
    pd.concat(paths).to_csv(OUT / "es_matched_paths.csv", index=False)
    out["n_did_events"] = {k: len(v) for k, v in sets.items()}
    (OUT / "results_event_study.json").write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
