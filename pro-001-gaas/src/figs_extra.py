"""Extra figures for the LaTeX report + theory calibration numbers."""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

import figlang
from common import PROCESSED, ROOT
from report import BASE, BLUE, B250, B600, INK2, MUTED, ORANGE, end_label

A = PROCESSED / "analysis"
FIG = figlang.figdir(ROOT)


def save(fig, n):
    figlang.localize(fig)
    fig.savefig(FIG / f"fig{n}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def tullock_S(n, I, V=1.0):
    """Symmetric equilibrium of an n-entrant Tullock contest for an attention pool V with a non-strategic incumbent of effective size I."""
    return (V * (n - 1) + np.sqrt(V ** 2 * (n - 1) ** 2 + 4 * n * V * I)) / (2 * n)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(A / "robust_archetype_centroids.csv")
    t = pd.read_csv(A / "robust_archetypes.csv").set_index("cluster")
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    cols = [BLUE, ORANGE, MUTED, B600]
    order = t.sort_values("late_level", ascending=False).index
    for j, cl in enumerate(order):
        row = c[c["cluster"] == cl].iloc[0]
        y = [row[f"m{i}"] * 100 for i in range(24)]
        ax.plot(range(24), y, color=cols[j], lw=2)
        lab = f"{row['name']}: {t.loc[cl, 'w_share_all']*100:.0f}% de lanzamientos".replace(".", ",")
        end_label(ax, 23, y[-1] + (4 if j == 1 else (-4 if j == 2 else 0)), lab, cols[j])
    ax.set_xlabel("Meses desde el lanzamiento")
    ax.set_ylabel("% del máximo de los 2 primeros años")
    ax.set_ylim(0, 105)
    fig.subplots_adjust(right=0.62)
    save(fig, 13)

    p = pd.read_csv(A / "es_matched_paths.csv")
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    for s, col, lab in (("LS | real", BLUE, "Lanzamientos GaaS"), ("LS | placebo -12m", MUTED, "Placebo (fecha falsa 12 meses antes)")):
        d = p[p["set"] == s]
        ax.fill_between(d["k"], d["lo"] * 100, d["hi"] * 100, color=col, alpha=0.13, linewidth=0)
        ax.plot(d["k"], d["D"] * 100, color=col, lw=2, label=lab)
    ax.axhline(0, color=BASE, lw=1)
    ax.axvspan(-12, -2, color=B250, alpha=0.12, lw=0)
    ax.text(-11.7, ax.get_ylim()[1] * 0.85, "ventana de emparejamiento", fontsize=8, color=INK2)
    ax.axvline(-0.5, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.set_xticks(range(-12, 13, 2))
    ax.set_xlabel("Meses desde el lanzamiento")
    ax.set_ylabel("Rivales vs. controles\nemparejados (%)")
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    save(fig, 14)

    m = pd.read_csv(A / "monthly.csv", parse_dates=["month"])
    last = m.iloc[-1]
    inc_share = float(last["ls_pre2018"] / last["ls_broad"])
    esr = json.loads((A / "results_event_study.json").read_text())
    ev = pd.read_csv(A / "es_aggregate_panel.csv")
    n_ls_events = ev[ev["ls"]]["event"].nunique()
    years = 2025.33 - 2019.42
    n_per_year = n_ls_events / years
    n = n_per_year
    S = ((n - 1) + inc_share) / n
    I = inc_share * S
    x = (S - I) / n
    share_each = x / S
    profit_each = share_each - x
    dissip = n * x
    theory = {"inc_share": inc_share, "n_entrants_per_year": n, "S": S, "I": I, "effort_each": x,
              "share_each": share_each, "profit_each": profit_each, "dissipation": dissip}

    cg = pd.read_csv(A / "congestion_by_tag.csv")
    ms = sm.OLS(np.log(cg["launches_per_year_23_25"]), sm.add_constant(np.log(cg["demand_2025"]))).fit(cov_type="HC1")
    theory["salop_slope"] = float(ms.params.iloc[1]); theory["salop_se"] = float(ms.bse.iloc[1]); theory["salop_n"] = len(cg)
    mi = sm.OLS(cg["alive12"] * 100, sm.add_constant(pd.DataFrame({"logcong": np.log(cg["congestion"]), "inc": cg["incumbency"]}))).fit(cov_type="HC1")
    theory["cong_coef"] = float(mi.params["logcong"]); theory["cong_se"] = float(mi.bse["logcong"])
    theory["inc_coef"] = float(mi.params["inc"]); theory["inc_se"] = float(mi.bse["inc"])

    from event_study import load, select_events
    W, meta, cls = load()
    evs = select_events(W, meta, cls)
    r = []
    for e in evs[evs["ls"]].itertuples():
        q = W.loc[e.appid].values
        if e.i0 + 12 < len(q):
            r.append((q[e.i0:e.i0 + 3].max(), q[e.i0 + 12]))
    d = pd.DataFrame(r, columns=["peak", "q12"])
    theory["p_big_q12_10k"] = float((d["q12"] >= 10_000).mean())
    theory["p_big_half_peak"] = float((d["q12"] >= 0.5 * d["peak"]).mean())
    theory["n_big_ls"] = len(d)
    cw = pd.read_csv(A / "entry_by_group.csv").set_index("group")
    theory["p_all_alive12"] = float(cw.loc["LS", "alive12"])
    L = 200.0
    theory["L_musd"] = L
    for k in ("p_big_q12_10k", "p_big_half_peak", "p_all_alive12"):
        pv = theory[k]
        theory[f"Vstar_{k}"] = (1 - pv) * L / pv
    (A / "results_theory.json").write_text(json.dumps(theory, indent=2), encoding="utf-8")

    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.4))
    ns = np.arange(1, 21)
    for Iv, col in ((0.25, B250), (I, BLUE), (0.9, B600)):
        Ss = tullock_S(ns, Iv)
        xs = np.clip((Ss - Iv) / ns, 0, None)
        Ss = np.where(xs > 0, Ss, Iv)
        axs[0].plot(ns, ns * xs * 100, color=col, lw=2, label=f"I/V = {Iv:.2f}".replace(".", ","))
        axs[1].plot(ns, (xs / Ss - xs) * 100, color=col, lw=2)
    axs[0].axvline(n, color=MUTED, lw=1, ls=(0, (4, 3)))
    axs[1].axvline(n, color=MUTED, lw=1, ls=(0, (4, 3)))
    axs[0].set_title("Gasto total de los entrantes (% de V)", fontsize=9.5, color=INK2, loc="left")
    axs[1].set_title("Beneficio esperado por entrante (% de V)", fontsize=9.5, color=INK2, loc="left")
    for ax in axs:
        ax.set_xlabel("Entrantes por año (n)")
        ax.set_xticks([1, 5, 10, 15, 20])
    axs[0].legend(frameon=False, fontsize=8.5)
    fig.tight_layout()
    save(fig, 15)
    print(json.dumps(theory, indent=1))


if __name__ == "__main__":
    main()
