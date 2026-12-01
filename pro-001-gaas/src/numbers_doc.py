"""Single source of truth for every number quoted in the paper and in the report."""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from common import PROCESSED
from latex_utils import math_commas

A = PROCESSED / "analysis"


LANG = "es"

EN = {
    "Todos": "All", "No LS": "Non-LS", "Sin sucesores de franquicia": "Excluding franchise successors",
    "LS sin sucesores": "LS excluding successors", "Sucesores de franquicia": "Franchise successors",
    "Grandes (base >= 100.000)": "Large (base >= 100,000)", "Base 15.000-100.000": "Base 15,000-100,000",
    "Conservan >= 50% del pico": "Keep >= 50% of peak", "Pierden > 50% del pico": "Lose > 50% of peak",
    "LS que conservan": "LS that keep their audience", "LS que se apagan": "LS that fade",
    "curada (A+B+regla)": "manual (A+B+rule)", "algorítmica ex ante": "algorithmic ex ante",
    "operativa (actualizaciones)": "operational (updates)",
    "curada": "manual", "algorítmica": "algorithmic", "índice continuo (0-4)": "continuous index (0-4)",
    "LS (curada)": "LS (manual)", "LS (algorítmica)": "LS (algorithmic)", "Online no LS": "Online non-LS",
    "Resto": "Other", "Otros": "Other", "1.000": "1,000", "2.500": "2,500", "p99 (1.522)": "p99 (1,522)",
    "meseta (no cae a la mitad en 2 años)": "plateau (does not halve within 2 years)",
    "pico en el mes 1 y caída a la mitad en 1 mes": "peak in month 1, halves within 1 month",
    "pico en el mes 0 y caída a la mitad en 1 mes": "peak in month 0, halves within 1 month",
}


def TL(s) -> str:
    """Label as shown in tables: Spanish wording (curada -> manual) or its English translation."""
    s = str(s)
    if LANG == "en":
        return EN.get(s, s)
    return s.replace("curada", "manual")


def es(x: float, d: int = 1) -> str:
    if LANG == "en":
        return f"{x:,.{d}f}"
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def pc(x: float, d: int = 0) -> str:
    return es(100 * x, d) + r"\,\%"


def tx(s: str) -> str:
    s = re.sub(r"[^\x20-\x7e]", "", str(s)).strip()
    for a, b in (("\\", ""), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("$", r"\$")):
        s = s.replace(a, b)
    return s


def acc(s: str) -> str:
    """Spanish accents as LaTeX macros (robust inside any table cell)."""
    for a, b in (("á", r"\'a"), ("é", r"\'e"), ("í", r"\'{\i}"), ("ó", r"\'o"), ("ú", r"\'u"), ("ñ", r"\~n")):
        s = s.replace(a, b)
    return s


def J(name):
    return json.loads((A / name).read_text(encoding="utf-8"))


def collect(lang: str = "es") -> dict:
    global LANG
    LANG = lang
    N: dict = {}
    m = pd.read_csv(A / "monthly.csv", parse_dates=["month"])
    oct_ = lambda y: m[m["month"] == f"{y}-10-01"].iloc[0]
    o18, o22, o26 = oct_(2018), oct_(2022), oct_(2026)
    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    frame_n = len(pd.read_parquet(PROCESSED / "frame.parquet"))
    res, rc, esr = J("results.json"), J("results_cohorts.json"), J("results_event_study.json")
    rb, th, dy, de, ew = J("results_robustness.json"), J("results_theory.json"), J("results_dynamics.json"), J("results_defense.json"), J("results_early_warning.json")
    eg = pd.read_csv(A / "entry_by_group.csv").set_index("group")
    ey = pd.read_csv(A / "entry_by_year.csv")
    lsy = ey[ey["group"] == "LS"].sort_values("year")
    cls = pd.read_csv(A / "classification.csv")

    non18, non26 = o18.total_players - o18.ls_broad, o26.total_players - o26.ls_broad
    N.update({
        "FRAMEN": es(frame_n, 0), "NAPPS": es(act["app_id"].nunique(), 0),
        "POPEST": es(rc["est_population"] / 1000, 0), "NSAMPLED": es(rc["n_sampled"], 0),
        "LS18": es(o18.ls_broad / 1e6, 1), "LS22": es(o22.ls_broad / 1e6, 1), "LS26": es(o26.ls_broad / 1e6, 1),
        "LSMULT": es(o26.ls_broad / o18.ls_broad, 1), "NON18": es(non18 / 1e6, 1), "NON26": es(non26 / 1e6, 1),
        "NONMULT": es(non26 / non18, 1), "TOT18": es(o18.total_players / 1e6, 1), "TOT26": es(o26.total_players / 1e6, 1),
        "SH18": pc(o18.ls_broad_share), "SH22": pc(o22.ls_broad_share), "SH26": pc(o26.ls_broad_share),
        "SHS18": pc(o18.ls_strict_share), "SHS26": pc(o26.ls_strict_share),
        "PRE": pc(o26.ls_pre2018 / o26.ls_broad), "NEW22": pc(o26.ls_2022plus / o26.ls_broad),
        "T5_18": pc(o18.top5_share_all), "T5_26": pc(o26.top5_share_all),
        "HHI18": es(o18.hhi_all, 0), "HHI26": es(o26.hhi_all, 0),
        "TOP3_18": pc(o18.ls_top3_share_of_ls), "TOP3_26": pc(o26.ls_top3_share_of_ls),
        "N1K18": str(int(o18.n_ls_ge1k)), "N1K26": str(int(o26.n_ls_ge1k)),
        "G18": es(o18.games, 0), "G26": es(o26.games, 0),
    })
    rows = ""
    for y in (2018, 2020, 2022, 2024, 2026):
        r = oct_(y)
        rows += f"{y} & {es(r.total_players/1e6,1)} & {es(r.ls_broad/1e6,1)} & {pc(r.ls_broad_share)} & {int(r.n_ls_ge1k)} & {pc(r.top5_share_all)} & {es(r.hhi_all,0)} \\\\\n"
    N["TAB_OCT"] = rows
    top = pd.read_csv(A / "top_ls_by_year.csv")
    a_, b_ = top[top.year == 2018].head(10), top[top.year == 2026].head(10)
    N["TAB_TOP"] = "".join(f"{i+1} & {tx(a_.iloc[i]['name'])[:30]} & {es(a_.iloc[i].avg_players/1000,0)} & {tx(b_.iloc[i]['name'])[:30]} & {es(b_.iloc[i].avg_players/1000,0)} \\\\\n" for i in range(10))

    L, O, T = eg.loc["LS"], eg.loc["Online no LS"], eg.loc["Otros"]
    km = rc["km"]
    N.update({
        "LREACH": pc(L.reach1k, 1), "OREACH": pc(O.reach1k, 1), "TREACH": pc(T.reach1k, 1),
        "LALIVE": pc(L.alive12, 1), "OALIVE": pc(O.alive12, 1), "TALIVE": pc(T.alive12, 1),
        "LALIVE_GIVEN": pc(L.alive12_given_reach1k), "OALIVE_GIVEN": pc(O.alive12_given_reach1k),
        "KMLS": pc(km["LS"]["S12"]), "KMO": pc(km["Online no LS"]["S12"]), "KMT": pc(km["Otros"]["S12"]),
        "LAUNCH18": es(lsy.iloc[0].est_launches, 0), "LAUNCH25": es(lsy.iloc[-1].est_launches, 0),
        "LAUNCHMAX": es(lsy.est_launches.max(), 0), "LAUNCHMAXY": str(int(lsy.loc[lsy.est_launches.idxmax(), "year"])),
        "SUCC18": es(lsy.iloc[0].est_reach1k, 0), "SUCC25": es(lsy.iloc[-1].est_reach1k, 0),
        "RATE18": pc(lsy.iloc[0].reach1k, 1), "RATE25": pc(lsy.iloc[-1].reach1k, 1),
        "NORECORD": pc(rc["no_record_share_weighted"]), "DELISTED": pc(rc["delisted_share_of_sample"]),
        "LS_PER_YEAR": es(lsy.est_launches.mean(), 0),
        "LS_REACH_PER_YEAR": es((lsy.est_launches * lsy.reach1k).mean(), 0),
        "LS_ALIVE_PER_YEAR": es(lsy.est_launches.mean() * L.alive12, 0),
    })
    N["TAB_REACH"] = "".join(
        f"{TL(g)} & {es(eg.loc[g].est_launches,0)} & {pc(eg.loc[g].reach1k,1)} [{pc(eg.loc[g].reach1k_lo,1)}; {pc(eg.loc[g].reach1k_hi,1)}] & {pc(eg.loc[g].alive12,1)} [{pc(eg.loc[g].alive12_lo,1)}; {pc(eg.loc[g].alive12_hi,1)}] \\\\\n"
        for g in ("LS", "Online no LS", "Otros"))
    cox = rb["cox"]
    N.update({"COXC": es(cox["curada"]["hr"], 2), "COXC_LO": es(cox["curada"]["lo"], 2), "COXC_HI": es(cox["curada"]["hi"], 2),
              "COXA": es(cox["algorítmica"]["hr"], 2), "COXA_LO": es(cox["algorítmica"]["lo"], 2), "COXA_HI": es(cox["algorítmica"]["hi"], 2),
              "COXI": es(cox["índice continuo (0-4)"]["hr"], 2),
              "COXRED_LO": pc(1 - max(cox["curada"]["hr"], cox["algorítmica"]["hr"])),
              "COXRED_HI": pc(1 - min(cox["curada"]["hr"], cox["algorítmica"]["hr"])),
              "COX_LOGBASE": es(cox["curada"]["hr_logbase"], 2), "COX_N": es(cox["curada"]["n"], 0)})
    N["P95"], N["P99"] = es(rb["quantiles"]["p95_base"], 0), es(rb["quantiles"]["p99_base"], 0)

    het = esr["aggregate_het"]
    ci = lambda v: (-(v["cum3"] + 1.96 * v["cum3_se"]) * 100, -(v["cum3"] - 1.96 * v["cum3_se"]) * 100)
    T0 = het["Todos"]
    N.update({"NEV": str(esr["n_events_candidate"]), "NEV_LS": str(esr["n_ls"]), "NEV_NO": str(esr["n_nonls"]),
              "SUB": es(-T0["cum3"] * 100, 0), "SUB_LO": es(ci(T0)[0], 0), "SUB_HI": es(ci(T0)[1], 0),
              "SUB_LS": es(-het["LS"]["cum3"] * 100, 0), "SUB_LS_LO": es(ci(het["LS"])[0], 0), "SUB_LS_HI": es(ci(het["LS"])[1], 0),
              "SUB_BIG": es(-het["Grandes (base >= 100.000)"]["cum3"] * 100, 0), "SUB_BIG_LO": es(ci(het["Grandes (base >= 100.000)"])[0], 0),
              "SUB_BIG_HI": es(ci(het["Grandes (base >= 100.000)"])[1], 0),
              "SUB_NOSUC": es(-het["Sin sucesores de franquicia"]["cum3"] * 100, 0), "NSUCC": str(esr["n_successors"])})
    N["TAB_HET"] = "".join(
        f"{tx(TL(k)).replace('>=', '$\\geq$').replace('> 50', '$>$ 50')} & {v['n_events']} & {es(-v['cum3']*100,0)} & [{es(ci(v)[0],0)}; {es(ci(v)[1],0)}] \\\\\n"
        for k, v in het.items() if "cum3" in v)
    mx = esr["matched"]
    mls, mpl, mno = mx["LS | real"], mx["LS | placebo -12m"], mx["No LS | real"]
    mpath = pd.read_csv(A / "es_matched_paths.csv")
    late = mpath[(mpath["set"] == "LS | real") & (mpath["k"].between(10, 12))]["D"].mean()
    rv = esr["rival_lag"]["LS"]
    N.update({"RIV0": es(-mls["coef"][0] * 100, 0), "RIV0_SE": es(mls["se"][0] * 100, 1), "RIV3": es(-mls["cum"][3] * 100, 0),
              "RIV3_SE": es(mls["cum_se"][3] * 100, 1), "RIV_NEV": str(mls["n_events"]), "RIV_MED": es(mls["median_rivals"], 0),
              "PLAC": f"{mpl['coef'][0]*100:+.0f}", "PLAC_P": es(mpl["p"][0], 2), "PLAC_NEV": str(mpl["n_events"]),
              "RIVNO": es(-mno["coef"][0] * 100, 0), "RIVNO_P": es(mno["p"][0], 2), "RIVLATE": es(-late * 100, 0),
              "RIV25": es(-rv["coef"][0] * 100, 0), "RIV25_P": es(rv["p"][0], 2),
              "OTHER_SUB": es(-T0["cum3"] * 100 + mls["cum"][3] * 100, 0)})

    cg = pd.read_csv(A / "congestion_by_tag.csv")
    sel = pd.concat([cg.head(6), cg.tail(6)]).drop_duplicates("tag")
    N["TAB_CONG"] = "".join(f"{tx(r.tag)} & {es(r.congestion,2)} & {es(r.launches_per_year_23_25,0)} & {es(r.demand_2025/1000,0)} & {pc(r.alive12,1)} & {pc(r.incumbency)} \\\\\n" for r in sel.itertuples())
    N.update({"NTAGS": str(len(cg)), "CONG_CORR": es(float(np.corrcoef(np.log(cg["congestion"]), cg["alive12"])[0, 1]), 2),
              "SALOP": es(th["salop_slope"], 2), "SALOP_SE": es(th["salop_se"], 2),
              "CONG_COEF": es(th["cong_coef"], 2), "CONG_SE": es(th["cong_se"], 2), "INC_COEF": es(th["inc_coef"], 2), "INC_SE": es(th["inc_se"], 2)})

    P, PN = dy["persistence"], dy["persistence_nonLS"]
    dst, ddy = dy["dynamic"]["static"], dy["dynamic"]["dynamic_at_M"]
    N.update({"INC_SHARE": pc(th["inc_share"]), "NENT": es(th["n_entrants_per_year"], 1), "IV": es(th["I"], 2),
              "SHARE_EACH": pc(th["share_each"], 1), "EFFORT_EACH": pc(th["effort_each"], 1), "PROFIT_EACH": pc(th["profit_each"], 2),
              "DISSIP": pc(th["dissipation"]),
              "PERS1": pc(P["1"]["annual_persistence"]), "PERS3": pc(P["3"]["annual_persistence"]), "PERS10": pc(P["10"]["annual_persistence"]),
              "PERS1N": pc(PN["1"]), "PERS3N": pc(PN["3"]), "PERS10N": pc(PN["10"]),
              "M10": es(dy["dynamic"]["M_top10"], 1), "M3": es(P["3"]["M_prize_multiplier"], 1),
              "TEN10": es(P["10"]["expected_tenure_years"], 1),
              "NDETH": str(len(dy["dethroners"]["10"])), "DETH": ", ".join(tx(d["name"]) for d in dy["dethroners"]["10"]),
              "NEWTOP10_26": pc(dy["new_share_top10_by_year"].get("2026", 0)),
              "PTOP10": pc(dy["p_big_ls_reaches_top10"]), "PTOP5": pc(dy["p_big_ls_reaches_top5"]), "NBIG": str(dy["n_big_ls"]),
              "SPEND_SCALED": es(dst["entrant_total_spend_xV"] * dy["dynamic"]["M_top10"], 1),
              "DYN_SPEND": es(ddy["entrant_total_spend_xV"], 2), "DYN_SHARE": pc(ddy["spend_share_of_prize"]),
              "DYN_PROFIT": pc(ddy["profit_each_xV"], 1), "DYN_PROFIT_DEF": pc(ddy["profit_each_defended_xV"], 1),
              "DEF_SPEND": es(ddy["defense_spend_xV"], 2), "DYN_SPEND_DEF": es(ddy["entrant_total_spend_defended_xV"], 2)})
    N["TAB_PERS"] = "".join(f"Top {k} & {pc(P[k]['annual_persistence'])} & {pc(PN[k])} & {es(P[k]['expected_tenure_years'],1)} & {es(P[k]['M_prize_multiplier'],1)} \\\\\n" for k in ("1", "3", "5", "10"))

    N.update({"PBIG10K": pc(th["p_big_q12_10k"]), "PBIGHALF": pc(th["p_big_half_peak"]), "PALL": pc(th["p_all_alive12"], 1),
              "V_BIG10K": es(th["Vstar_p_big_q12_10k"], 0), "V_BIGHALF": es(th["Vstar_p_big_half_peak"], 0),
              "V_ALL": es(th["Vstar_p_all_alive12"] / 1000, 1)})

    dls, dpost, dfe = de["LS|d_n|k-1..0"], de["LS|d_n|k1..3"], de["defense_effect_LS"]
    gib, tc, cs_ = dy["gibrat"], dy["tag_concentration"], de["content_scale"]
    N.update({"DEF0": es(dls["mean"], 2), "DEF0_LO": es(dls["lo"], 2), "DEF0_HI": es(dls["hi"], 2), "DEFBASE": es(de["base_rate_ls_rivals"], 1),
              "DEFPOST": es(dpost["mean"], 2), "DEFPOST_LO": es(dpost["lo"], 2), "DEFPOST_HI": es(dpost["hi"], 2),
              "DEFEFF": es(dfe["coef"] * 100, 0), "DEFEFF_SE": es(dfe["se"] * 100, 0), "DEFEFF_P": es(dfe["p"], 2), "DEFSHARE": pc(dfe["share_defending"]),
              "GIB_LS": es(gib["slope_LS"]["coef"], 3), "GIB_NO": es(gib["slope_noLS"]["coef"], 3), "GIB_INT_P": es(gib["lq:ls"]["p"], 2),
              "TC_COEF": es(tc["log_hhi_online"]["coef"], 2), "TC_P": es(tc["log_hhi_online"]["p"], 2), "TC_N": str(tc["n_tags"]),
              "CS_LS": es(cs_["elasticity_LS"], 2), "CS_NO": es(cs_["elasticity_noLS_only"], 2), "CS_LEVEL": es(float(np.exp(cs_["LS_level"])), 1)})

    si = pd.read_parquet(PROCESSED / "service_index.parquet").set_index("appid")
    rev = cls[cls["reviewed"]].copy()
    rev["cur"] = rev["label"].isin(["A", "B"])
    rev["alg"] = rev["appid"].map(si["ls_algo"]).fillna(False).astype(bool)
    tp = int((rev.cur & rev.alg).sum()); fp = int((~rev.cur & rev.alg).sum()); fn = int((rev.cur & ~rev.alg).sum())
    cc = res["classification_counts"]
    N.update({"NA": str(cc.get("A", 0)), "NB": str(cc.get("B", 0)), "NP": es(cc.get("proxy", 0), 0), "NREV": str(len(rev)),
              "PREC": pc(tp / (tp + fp)), "REC": pc(tp / (tp + fn))})
    mass = rb["mass_by_definition"]
    N["TAB_DEFS"] = "".join(f"{TL(k)} & {es(v['2018']['ls_players']/1e6,1)} & {es(v['2026']['ls_players']/1e6,1)} & {pc(v['2018']['share'])} & {pc(v['2026']['share'])} & {pc(v['pre2018_share_2026'])} \\\\\n" for k, v in mass.items())
    N["TAB_COX"] = "".join(f"{TL(k)} & {es(v['hr'],2)} & [{es(v['lo'],2)}; {es(v['hi'],2)}] & {(('$<$0.001' if LANG == 'en' else '$<$0,001') if v['p'] < 0.001 else es(v['p'],3))} \\\\\n" for k, v in cox.items())
    grid = pd.read_csv(A / "robust_grid.csv")
    def gg(t, d, g, c):
        x = grid[(grid.threshold == t) & (grid.definition == d) & (grid.group == g)]
        return float(x[c].iloc[0])
    cols = ("S12_d10", "S12_d20", "S12_d30")
    gap_c = [gg(t, "LS (curada)", "LS (curada)", c) - gg(t, "LS (curada)", "Online no LS", c) for t in grid.threshold.unique() for c in cols]
    gap_a = [gg(t, "LS (algorítmica)", "LS (algorítmica)", c) - gg(t, "LS (algorítmica)", "Online no LS", c) for t in grid.threshold.unique() for c in cols]
    N.update({"GAP_LO": es(min(gap_c) * 100, 0), "GAP_HI": es(max(gap_c) * 100, 0), "GAPA_LO": es(min(gap_a) * 100, 0), "GAPA_HI": es(max(gap_a) * 100, 0)})
    N["TAB_GRID"] = "".join(f"{TL(r.threshold)} & {TL(r.definition)} & {TL(r.group)} & {r.n_traction} & {pc(r.reach,1)} & {pc(r.alive12,1)} & {pc(r.S12_d10)} & {pc(r.S12_d20)} & {pc(r.S12_d30)} \\\\\n" for r in grid.itertuples())
    arch = pd.read_csv(A / "robust_archetypes.csv").sort_values("late_level", ascending=False)
    pl = arch.iloc[0]
    N.update({"ARCH_K": str(rb["archetypes"]["k"]), "ARCH_N": es(rb["archetypes"]["n"], 0),
              "ARCH_PL_SHARE": pc(pl.w_share_all), "ARCH_PL_LS": pc(pl.share_of_LS_cur), "ARCH_PL_NO": pc(pl.share_of_nonLS),
              "ARCH_PL_ALIVE": pc(rb["archetypes"]["alive_fixed_by_cluster"].get(pl["name"], np.nan))})
    N["TAB_ARCH"] = "".join(f"{acc(TL(r.name))} & {r.n} & {pc(r.w_share_all)} & {pc(r.share_of_LS_cur)} & {pc(r.share_of_LS_algo)} & {pc(r.share_of_nonLS)} \\\\\n" for r in arch.itertuples())
    ney = rb["neyman"]
    N.update({"NEY_ACT": es(ney["var_ratio_actual_vs_neyman"], 2), "NEY_PROP": es(ney["var_ratio_proportional_vs_neyman"], 2),
              "EW_AUC": es(ew["auc_model"], 2), "EW_NAIVE": es(ew["auc_naive_m2_base"], 2)})
    pop = pd.read_csv(PROCESSED / "population2.csv")
    st = pop.groupby("stratum").agg(N=("appid", "size"), n=("selected", "sum"), p=("sampling_prob", "first"))
    lab = {"listed_rc>=200": r"En tienda, $\geq 200$ reseñas", "listed_rc50-199": "En tienda, 50--199 reseñas",
           "listed_rc1-49": "En tienda, 1--49 reseñas", "listed_rc0": "En tienda, sin reseñas",
           "delisted_rv>=50": r"Fuera de tienda, $\geq 50$ reseñas", "delisted_rv<50": "Fuera de tienda, $<50$ reseñas"}
    if LANG == "en":
        lab = {"listed_rc>=200": r"Listed, $\geq 200$ reviews", "listed_rc50-199": "Listed, 50--199 reviews",
               "listed_rc1-49": "Listed, 1--49 reviews", "listed_rc0": "Listed, no reviews",
               "delisted_rv>=50": r"Delisted, $\geq 50$ reviews", "delisted_rv<50": "Delisted, $<50$ reviews"}
    N["TAB_STRATA"] = "".join(f"{lab[k]} & {es(st.loc[k,'N'],0)} & {es(st.loc[k,'n'],0)} & {pc(st.loc[k,'p'])} \\\\\n" for k in lab)
    ld = pd.read_parquet(PROCESSED / "launch_dates.parquet")
    N["NREDATED"] = es(int(ld["redated"].sum()), 0)
    N["NSUPP"] = es(int((pop["population"] == "listed_ea_supplement").sum()), 0)
    return N


def fill(template: str, N: dict) -> str:
    out = template
    for k, v in N.items():
        out = out.replace(f"<<{k}>>", v)
    out = math_commas(out)
    left = re.findall(r"<<[A-Z0-9_]+>>", out)
    assert not left, f"unfilled: {sorted(set(left))}"
    return out


if __name__ == "__main__":
    N = collect()
    for k in sorted(N):
        if not k.startswith("TAB_"):
            print(k, "=", N[k])
