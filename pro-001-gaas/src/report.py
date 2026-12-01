"""Build the self-contained HTML report (charts embedded as PNG)."""
from __future__ import annotations

import base64
import html
import io
import json
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import figlang
from common import PROCESSED, ROOT
from event_study import K_RIVALS

A = PROCESSED / "analysis"
WRITE_HTML = False
OUT = ROOT / "reports"

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
B250, B450, B600 = "#86b6ef", "#2a78d6", "#184f95"
INK, INK2, MUTED, GRID, BASE, SURF, REST = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb", "#c9c8c0"

plt.rcParams.update({
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "axes.edgecolor": BASE, "axes.labelcolor": INK2, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "font.size": 10, "axes.titlesize": 10,
    "font.family": "DejaVu Sans",
})


def es(x: float, d: int = 1) -> str:
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def pct(x: float, d: int = 0) -> str:
    return es(100 * x, d) + "%"


_FIG = [0]


def png(fig) -> str:
    """Return a base64 data URI and also save reports/latex/figs/figN.png for the LaTeX report."""
    _FIG[0] += 1
    figdir = figlang.figdir(ROOT)
    figlang.localize(fig)
    fig.savefig(figdir / f"fig{_FIG[0]}.png", dpi=200, bbox_inches="tight")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=170, bbox_inches="tight")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def clean(s: str) -> str:
    s = re.sub(r"[^\x20-\x7e]", "", str(s)).strip()
    return html.escape(s)


def style_time(ax):
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlabel("")


def end_label(ax, x, y, text, color):
    ax.annotate(text, (x, y), xytext=(6, 0), textcoords="offset points", va="center",
                color=color, fontsize=9, annotation_clip=False)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    m = pd.read_csv(A / "monthly.csv", parse_dates=["month"])
    res = json.loads((A / "results.json").read_text())
    km = pd.read_csv(A / "km_curves.csv")
    co = pd.read_csv(A / "cohorts.csv")
    top = pd.read_csv(A / "top_ls_by_year.csv")
    mm = m[m["month"] >= "2018-01-01"].copy()
    mm["ls_b_ext"] = mm["ls_broad"] - mm["ls_strict"]
    mm["non_ls"] = mm["total_players"] - mm["ls_broad"]
    last = mm.iloc[-1]
    first_oct = mm[mm["month"] == "2018-10-01"].iloc[0]
    x_end = mm["month"].iloc[-1]

    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    ax.stackplot(mm["month"], mm["ls_strict"] / 1e6, mm["ls_b_ext"] / 1e6, mm["non_ls"] / 1e6,
                 colors=[B600, B250, REST], edgecolor=SURF, linewidth=1.2)
    style_time(ax)
    ax.set_ylabel("Jugadores simultáneos promedio (millones)")
    ax.set_xlim(mm["month"].iloc[0], x_end)
    ytop = last["total_players"] / 1e6
    end_label(ax, x_end, last["ls_strict"] / 2e6, "GaaS núcleo", B600)
    end_label(ax, x_end, (last["ls_strict"] + last["ls_b_ext"] / 2) / 1e6, "GaaS extendido", "#256abf")
    end_label(ax, x_end, (last["ls_broad"] + last["non_ls"] / 2) / 1e6, "No GaaS", INK2)
    fig.subplots_adjust(right=0.86)
    f1 = png(fig)

    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    ax.plot(mm["month"], mm["ls_broad_share"] * 100, color=BLUE, lw=2)
    ax.plot(mm["month"], mm["ls_strict_share"] * 100, color=B600, lw=2, ls=(0, (5, 2)))
    style_time(ax)
    ax.set_ylim(30, 75)
    ax.set_ylabel("% de los jugadores simultáneos")
    ax.set_xlim(mm["month"].iloc[0], x_end)
    end_label(ax, x_end, last["ls_broad_share"] * 100, "GaaS amplio", BLUE)
    end_label(ax, x_end, last["ls_strict_share"] * 100, "GaaS núcleo", B600)
    fig.subplots_adjust(right=0.86)
    f2 = png(fig)

    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    ax.stackplot(mm["month"], mm["ls_pre2018"] / 1e6, mm["ls_2018_21"] / 1e6, mm["ls_2022plus"] / 1e6,
                 colors=[B600, B450, B250], edgecolor=SURF, linewidth=1.2)
    style_time(ax)
    ax.set_ylabel("Jugadores GaaS simultáneos (millones)")
    ax.set_xlim(mm["month"].iloc[0], x_end)
    end_label(ax, x_end, last["ls_pre2018"] / 2e6, "Lanzados antes de 2018", B600)
    end_label(ax, x_end, (last["ls_pre2018"] + last["ls_2018_21"] / 2) / 1e6, "2018-2021", "#256abf")
    end_label(ax, x_end, (last["ls_pre2018"] + last["ls_2018_21"] + last["ls_2022plus"] / 2) / 1e6, "2022 o después", "#256abf")
    fig.subplots_adjust(right=0.78)
    f3 = png(fig)

    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    ax.plot(mm["month"], mm["top5_share_all"] * 100, color=ORANGE, lw=2)
    ax.plot(mm["month"], mm["ls_top3_share_of_ls"] * 100, color=BLUE, lw=2)
    style_time(ax)
    ax.set_ylim(0, 80)
    ax.set_ylabel("% de la actividad")
    ax.set_xlim(mm["month"].iloc[0], x_end)
    end_label(ax, x_end, last["top5_share_all"] * 100, "Top 5 de todo Steam", ORANGE)
    end_label(ax, x_end, last["ls_top3_share_of_ls"] * 100, "Top 3 dentro de GaaS", BLUE)
    fig.subplots_adjust(right=0.78)
    f4 = png(fig)

    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    ax.plot(mm["month"], mm["n_ls_ge1k"], color=BLUE, lw=2)
    ax.plot(mm["month"], mm["n_ls_ge10k"], color=B600, lw=2, ls=(0, (5, 2)))
    style_time(ax)
    ax.set_ylabel("Cantidad de juegos GaaS")
    ax.set_xlim(mm["month"].iloc[0], x_end)
    ax.set_ylim(0, None)
    end_label(ax, x_end, last["n_ls_ge1k"], "≥ 1.000 jugadores", BLUE)
    end_label(ax, x_end, last["n_ls_ge10k"], "≥ 10.000", B600)
    fig.subplots_adjust(right=0.80)
    f5 = png(fig)

    rc = json.loads((A / "results_cohorts.json").read_text())
    kmw = pd.read_csv(A / "km_weighted.csv")
    eg = pd.read_csv(A / "entry_by_group.csv").set_index("group")
    ey = pd.read_csv(A / "entry_by_year.csv")

    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    spec = {"LS": (BLUE, "GaaS"), "Online no LS": (ORANGE, "Online no GaaS"), "Otros": (MUTED, "Otros (un jugador, etc.)")}
    ends = []
    for g, (col, lab) in spec.items():
        d = kmw[kmw["group"] == g]
        ax.step(d["t"], d["surv"] * 100, where="post", color=col, lw=2)
        ends.append([d[d["t"] <= 36]["surv"].iloc[-1] * 100, lab, col])
    ends.sort(key=lambda e: -e[0])
    for i in range(1, len(ends)):
        ends[i][0] = min(ends[i][0], ends[i - 1][0] - 6)
    for y, lab, col in ends:
        end_label(ax, 36, y, lab, col)
    ax.set_xlim(0, 36)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Meses desde el lanzamiento")
    ax.set_ylabel("% aún sobre 20% de su base")
    fig.subplots_adjust(right=0.74)
    f6 = png(fig)

    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.4), sharey=False)
    cols = {"LS": BLUE, "Online no LS": ORANGE, "Otros": MUTED}
    for ax, key, ttl in ((axs[0], "reach1k", "Llega a ≥ 1.000 jugadores en los 3 primeros meses"),
                         (axs[1], "alive12", "Sigue con ≥ 1.000 jugadores al mes 12")):
        for i, g in enumerate(cols):
            v, lo, hi = eg.loc[g, key] * 100, eg.loc[g, key + "_lo"] * 100, eg.loc[g, key + "_hi"] * 100
            ax.bar(i, v, color=cols[g], width=0.62)
            ax.errorbar(i, v, yerr=[[v - lo], [hi - v]], color=INK2, capsize=3, lw=1)
            ax.text(i, hi + 0.25, f"{v:.1f}%".replace(".", ","), ha="center", va="bottom", fontsize=9, color=INK2)
        ax.set_xticks(range(3))
        ax.set_xticklabels(list(cols), fontsize=9)
        ax.set_title(ttl, fontsize=9.5, color=INK2, loc="left")
        ax.set_ylim(0, eg.loc[list(cols), key + "_hi"].max() * 100 * 1.3)
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("% de los lanzamientos 2018-2025")
    fig.tight_layout()
    f7 = png(fig)

    ly_ = ey[ey["group"] == "LS"].sort_values("year")
    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    ax.bar(ly_["year"].astype(str), ly_["est_launches"], color=B250, width=0.62, label="Lanzamientos GaaS")
    ax.bar(ly_["year"].astype(str), ly_["est_reach1k"], color=BLUE, width=0.62, label="Con ≥ 1.000 jugadores")
    for x, a_, b_ in zip(ly_["year"].astype(str), ly_["est_launches"], ly_["est_reach1k"]):
        ax.text(x, a_ + 12, f"{int(round(b_))} de {int(round(a_))}", ha="center", va="bottom", fontsize=8.5, color=INK2)
    ax.set_ylim(0, ly_["est_launches"].max() * 1.12)
    ax.set_ylabel("Lanzamientos (estimado ponderado)")
    ax.set_xlabel("Año de lanzamiento")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    f8 = png(fig)

    esr = json.loads((A / "results_event_study.json").read_text())
    esd = pd.read_csv(A / "es_did.csv")
    esp = pd.read_csv(A / "es_persistence.csv")

    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    for j, (g, col) in enumerate((("LS", BLUE), ("No LS", ORANGE))):
        a_ = esr["aggregate"][g]
        x = [h + 0.0 + (j - 0.5) * 0.18 for h in range(4)]
        y = a_["cum"]
        err = [1.96 * v for v in a_["cum_se"]]
        ax.errorbar(x, y, yerr=err, fmt="o-", color=col, capsize=3, lw=1.8, ms=6,
                    label=("Lanzamientos GaaS" if g == "LS" else "Lanzamientos no GaaS (superventas)"))
    ax.axhline(0, color=BASE, lw=1)
    ax.axhline(-1, color=BASE, lw=1, ls=(0, (4, 3)))
    ax.text(0.5, 0.04, "0 = todo es expansión", ha="center", va="bottom", fontsize=8.5, color=INK2)
    ax.text(0.5, -1.04, "−1 = todo es sustitución", ha="center", va="top", fontsize=8.5, color=INK2)
    ax.set_xticks(range(4))
    ax.set_xticklabels(["mismo mes", "+1 mes", "+2 meses", "+3 meses"])
    ax.set_ylabel("Cambio del resto de Steam\npor cada jugador del juego nuevo")
    ax.set_ylim(-2.1, 0.7)
    ax.legend(frameon=False, loc="lower left", fontsize=9)
    ax.grid(axis="x", visible=False)
    f9 = png(fig)

    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    for g, col in (("LS", BLUE), ("No LS", ORANGE)):
        d = esd[esd["group"] == g]
        ax.fill_between(d["k"], d["D_lo"] * 100, d["D_hi"] * 100, color=col, alpha=0.13, linewidth=0)
        ax.plot(d["k"], d["D_mean"] * 100, color=col, lw=2)
        end_label(ax, d["k"].max(), d["D_mean"].iloc[-1] * 100, "GaaS" if g == "LS" else "No GaaS", col)
    ax.axhline(0, color=BASE, lw=1)
    ax.axvline(-0.5, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.text(-0.35, ax.get_ylim()[1] * 0.92, "lanzamiento", fontsize=8.5, color=INK2, va="top")
    ax.set_xticks(range(-6, 13, 2))
    ax.set_xlabel("Meses desde el lanzamiento (mes 0 = mes de lanzamiento, parcial)")
    ax.set_ylabel("Rivales vs. control (%)")
    fig.subplots_adjust(right=0.9)
    f10 = png(fig)

    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    per = esr["persistence"]
    xs = {"Antes (m. -3 a -1)": "D_pre", "Inicio (m. 0 a 3)": "D_early", "Final (m. 10 a 12)": "D_late"}
    for j, (key, col, lab) in enumerate((("LS|conserva", BLUE, "El juego nuevo conserva ≥ 50% de su pico"),
                                         ("LS|pierde", ORANGE, "El juego nuevo pierde > 50% de su pico"))):
        if key not in per:
            continue
        ys = [per[key][v] * 100 for v in xs.values()]
        ax.plot(range(3), ys, "o-", color=col, lw=2, ms=6, label=f"{lab} (n={per[key]['n']})")
    ax.axhline(0, color=BASE, lw=1)
    ax.set_xticks(range(3))
    ax.set_xticklabels(list(xs))
    ax.set_ylabel("Rivales vs. control (%)")
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    ax.grid(axis="x", visible=False)
    f11 = png(fig)

    cg = pd.read_csv(A / "congestion_by_tag.csv")
    ew = json.loads((A / "results_early_warning.json").read_text())
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    heavy = cg["ls_share_launches"] >= 0.2
    for mask, col, lab in ((~heavy, BLUE, "Subgéneros"), (heavy, ORANGE, "Subgéneros con ≥ 20% de lanzamientos GaaS")):
        d = cg[mask]
        ax.scatter(d["congestion"], d["alive12"] * 100, s=12 + 140 * (d["demand_2025"] / cg["demand_2025"].max()) ** 0.5,
                   color=col, alpha=0.75, edgecolor=SURF, linewidth=0.8, label=lab)
    show = ["2D Platformer", "Visual Novel", "Action-Adventure", "Bullet Hell", "FPS", "Survival",
            "Massively Multiplayer", "Open World Survival Craft", "Base Building", "Character Customization",
            "Military", "Third-Person Shooter", "Crafting", "Roguelike"]
    for r in cg[cg["tag"].isin(show)].itertuples():
        ax.annotate(r.tag, (r.congestion, r.alive12 * 100), xytext=(4, 3), textcoords="offset points", fontsize=7.5, color=INK2)
    ax.set_xscale("log")
    ax.set_xlabel("Congestión: lanzamientos/año (2023-2025) por cada 1.000 jugadores del subgénero (log)")
    ax.set_ylabel("% de lanzamientos con ≥ 1.000\njugadores al mes 12")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    f12 = png(fig)

    def top_table(year):
        t = top[top["year"] == year].head(10)
        rows = "".join(f"<tr><td>{r.rank}</td><td>{clean(r.name)}</td><td class='n'>{es(r.avg_players,0)}</td></tr>" for r in t.itertuples())
        lab = f"{year}" + (" (ene-oct)" if year == 2026 else "")
        return f"<div class='tbl'><h4>{lab}</h4><table><tr><th>#</th><th>Juego</th><th class='n'>Jugadores prom.</th></tr>{rows}</table></div>"

    oct_rows = []
    for y in range(2018, 2027):
        r = mm[mm["month"] == f"{y}-10-01"].iloc[0]
        oct_rows.append(
            f"<tr><td>{y}</td><td class='n'>{es(r.total_players/1e6,2)}</td><td class='n'>{es(r.ls_broad/1e6,2)}</td>"
            f"<td class='n'>{pct(r.ls_broad_share)}</td><td class='n'>{pct(r.ls_strict_share)}</td>"
            f"<td class='n'>{int(r.n_ls_ge1k)}</td><td class='n'>{pct(r.top5_share_all)}</td><td class='n'>{es(r.hhi_all,0)}</td></tr>")

    ls_y = ey[ey["group"] == "LS"].sort_values("year")
    base_by_year = co[co["ls_curated"] & (co["baseline"] >= 1000)].groupby("year")["baseline"].median()
    ncoh = [v["n"] for v in res["ls_by_launch_year"].values()]
    _ld = pd.read_parquet(PROCESSED / "launch_dates.parquet")
    n_redated = int(_ld["redated"].sum())
    n_supp = int((pd.read_csv(PROCESSED / "population2.csv")["population"] == "listed_ea_supplement").sum())
    ncoh_txt = f"{min(ncoh)}-{max(ncoh)}"
    het = esr["aggregate_het"]
    het_rows = "".join(
        f"<tr><td>{k}</td><td class='n'>{v['n_events']}</td><td class='n'>{es(-v['cum3']*100,0)}</td>"
        f"<td class='n'>{es(-(v['cum3']+1.96*v['cum3_se'])*100,0)} a {es(-(v['cum3']-1.96*v['cum3_se'])*100,0)}</td></tr>"
        for k, v in het.items() if "cum3" in v)
    cg_sel = pd.concat([cg.head(6), cg[cg["ls_share_launches"] >= 0.2], cg.tail(6)]).drop_duplicates("tag")
    cg_rows = "".join(
        f"<tr><td>{r.tag}</td><td class='n'>{es(r.congestion,2)}</td><td class='n'>{es(r.launches_per_year_23_25,0)}</td>"
        f"<td class='n'>{es(r.demand_2025/1000,0)}</td><td class='n'>{pct(r.alive12,1)}</td><td class='n'>{pct(r.incumbency)}</td></tr>"
        for r in cg_sel.itertuples())
    cg_corr = float(np.corrcoef(np.log(cg["congestion"]), cg["alive12"])[0, 1])
    h = res["headline"]
    h18, h26 = h["2018-10-01"], h["2026-10-01"]
    ls_mult = h26["ls_broad"] / h18["ls_broad"]
    non18 = h18["total_players"] - h18["ls_broad"]
    non26 = h26["total_players"] - h26["ls_broad"]
    pre = last["ls_pre2018"] / last["ls_broad"]
    new22 = last["ls_2022plus"] / last["ls_broad"]
    LS, NO, NOS = "LS (A+B)", "Non-LS online", "Non-LS"
    ly = res["ls_by_launch_year"]
    prox = "LS rule-proxy (F2P/MMO online)"

    ci = lambda c, se: (c - 1.96 * se, c + 1.96 * se)
    ag_ls, ag_no = esr["aggregate"]["LS"], esr["aggregate"]["No LS"]
    rv_ls, rv_no = esr["rival_lag"]["LS"], esr["rival_lag"]["No LS"]
    ls_keep, ls_fade = per["LS|conserva"], per["LS|pierde"]
    ag_ls_c3 = ci(ag_ls["cum"][3], ag_ls["cum_se"][3])
    ag_no_c3 = ci(ag_no["cum"][3], ag_no["cum_se"][3])
    rv_ls_c0 = ci(rv_ls["coef"][0], rv_ls["se"][0])
    kpis = [
        (es(h26["ls_broad"] / 1e6, 1) + " M", "jugadores simultáneos promedio en juegos como servicio (oct-2026)"),
        (pct(h26["ls_broad_share"]), f"de la actividad de Steam (era {pct(h18['ls_broad_share'])} en oct-2018)"),
        (str(int(h26["n_ls_ge1k"])), f"juegos LS con ≥ 1.000 jugadores (eran {int(h18['n_ls_ge1k'])} en 2018)"),
        (pct(eg.loc["LS", "alive12"], 1), f"de los lanzamientos LS 2018-2025 sigue con ≥ 1.000 jugadores al mes 12 (online no LS: {pct(eg.loc['Online no LS', 'alive12'], 1)}; resto: {pct(eg.loc['Otros', 'alive12'], 1)})"),
    ]
    kpi_html = "".join(f"<div class='kpi'><div class='kv'>{v}</div><div class='kl'>{l}</div></div>" for v, l in kpis)

    page = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The Live-Service Paradox - Informe de datos</title>
<style>
:root {{ color-scheme: light; --bg:#f9f9f7; --surface:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e; --muted:#898781; --line:#e1e0d9; --blue:#2a78d6; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif; }}
main {{ max-width:880px; margin:0 auto; padding:40px 16px 80px; }}
h1 {{ font-size:30px; line-height:1.2; margin:0 0 6px; }}
h2 {{ font-size:21px; margin:46px 0 8px; }} h3 {{ font-size:16px; margin:26px 0 6px; }} h4 {{ margin:0 0 6px; font-size:14px; }}
.sub {{ color:var(--ink2); margin:0 0 26px; }}
p {{ margin:8px 0; max-width:70ch; }}
.kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; margin:22px 0 8px; }}
.kpi {{ background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
.kv {{ font-size:30px; font-weight:650; color:var(--blue); line-height:1.1; }} .kl {{ font-size:13px; color:var(--ink2); margin-top:6px; }}
figure {{ margin:14px 0 4px; background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:12px; }}
figure img {{ width:100%; height:auto; display:block; }} figcaption {{ font-size:13px; color:var(--ink2); margin-top:6px; }}
table {{ border-collapse:collapse; width:100%; font-size:14px; }} th,td {{ padding:6px 8px; border-bottom:1px solid var(--line); text-align:left; }}
th {{ color:var(--ink2); font-weight:600; }} .n {{ text-align:right; font-variant-numeric:tabular-nums; }}
.tables {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:14px; margin:12px 0; }}
.tbl {{ background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:10px 12px; }}
.box {{ background:var(--surface); border:1px solid var(--line); border-left:4px solid var(--blue); border-radius:8px; padding:12px 16px; margin:14px 0; }}
.warn {{ border-left-color:#eb6834; }}
code {{ background:#f0efec; padding:1px 5px; border-radius:4px; font-size:13px; }}
.scroll {{ overflow-x:auto; }}
</style></head><body><main>
<h1>The Live-Service Paradox</h1>
<p class="sub">Etapa 1-2 · ¿Cuánta gente juega juegos como servicio en Steam y cómo evolucionó? · datos hasta octubre de 2026</p>

<div class="kpis">{kpi_html}</div>

<h2>Resumen</h2>
<p><b>La masa de jugadores en juegos como servicio (LS) se duplicó, pero Steam en su conjunto creció más rápido.</b>
En octubre de 2026 hay en promedio {es(h26['ls_broad']/1e6,1)} millones de jugadores simultáneos en juegos LS, {es(ls_mult,1)} veces los {es(h18['ls_broad']/1e6,1)} millones de octubre de 2018.
Fuera del segmento LS la actividad pasó de {es(non18/1e6,1)} a {es(non26/1e6,1)} millones ({es(non26/non18,1)} veces).
Resultado: la participación LS baja de {pct(h18['ls_broad_share'])} a {pct(h26['ls_broad_share'])}, aunque sigue siendo la mitad del tiempo de juego simultáneo.</p>
<p><b>La masa LS sigue en manos de incumbentes.</b> {pct(pre)} de los jugadores LS de oct-2026 juega a títulos lanzados antes de 2018 (Counter-Strike 2, Dota 2, PUBG, Team Fortress 2, etc.); los lanzados desde 2022 aportan {pct(new22)}.
Hay más competidores relevantes ({int(h18['n_ls_ge1k'])} → {int(h26['n_ls_ge1k'])} juegos LS con ≥ 1.000 jugadores).</p>
<p><b>Entrada: más intentos, misma tasa de éxito.</b> Entre los ≈{es(rc['est_population']/1000,0)} mil lanzamientos de 2018-2025 (estimación ponderada que incluye cola larga y juegos retirados), {pct(eg.loc['LS','reach1k'],1)} de los LS llega a 1.000 jugadores en sus tres primeros meses ({pct(eg.loc['Online no LS','reach1k'],1)} online no LS; {pct(eg.loc['Otros','reach1k'],1)} el resto) y {pct(eg.loc['LS','alive12'],1)} sigue ahí un año después ({pct(eg.loc['Online no LS','alive12'],1)} y {pct(eg.loc['Otros','alive12'],1)}).
Los LS lanzados por año pasaron de ≈{es(ls_y.iloc[0]['est_launches'],0)} (2018) a ≈{es(ls_y.iloc[-1]['est_launches'],0)} (2025), pero los que llegan a 1.000 jugadores son ≈{es(ls_y.iloc[0]['est_reach1k'],0)} y ≈{es(ls_y.iloc[-1]['est_reach1k'],0)}: la tasa de éxito casi no cambió.
Hay que lanzar ≈{es(1/eg.loc['LS','alive12'],0)} juegos LS para tener uno que sostenga 1.000 jugadores al año: una probabilidad baja y estable que habrá que contrastar con los beneficios del éxito extraordinario (H4).</p>
<p><b>Atención escasa.</b> Un estudio de eventos sobre {esr['n_events_candidate']} lanzamientos grandes sugiere que casi no hay expansión neta: por cada 100 jugadores que suma un lanzamiento grande, el resto de Steam pierde ≈{es(-het['Todos']['cum3']*100,0)} a tres meses (IC 95%: {es(-(het['Todos']['cum3']+1.96*het['Todos']['cum3_se'])*100,0)} a {es(-(het['Todos']['cum3']-1.96*het['Todos']['cum3_se'])*100,0)}). Esas pérdidas se reparten por toda la plataforma: los rivales directos pierden poco y solo en el primer mes (sección 4).</p>
<p>Esto es compatible con la idea de la propuesta (entrada creciente en un mercado con mucha competencia y dominado por incumbentes), pero <b>no la demuestra</b>: no medimos costos, ingresos ni decisiones de las empresas. Mirá los límites en la sección final.</p>

<div class="box"><b>Correcciones de esta versión (revisión).</b>
(1) <b>Fechas de lanzamiento.</b> La tienda muestra la fecha de la versión 1.0, no la del acceso anticipado: Palworld figuraba en 2026 (tuvo más de 1 millón de jugadores en enero de 2024), Valheim en 2026, Rust en 2018. Ahora la fecha de lanzamiento es la más temprana entre la tienda, el dataset de Hugging Face y el primer mes con actividad real ({es(n_redated,0)} juegos cambian de fecha). Efectos: la supervivencia a 12 meses de los LS con tracción baja de 51% a {pct(rc['km']['LS']['S12'])}; la de online no LS, de 26% a {pct(rc['km']['Online no LS']['S12'])}; la masa LS en títulos anteriores a 2018 sube de 60% a {pct(pre)} (junto con la corrección 3). Se sumaron a la muestra {es(n_supp,0)} juegos de acceso anticipado que antes quedaban afuera.
(2) <b>Estudio de eventos.</b> Se excluyen relanzamientos (juegos con actividad previa) y se marcan sucesores de franquicia; los resultados se mantienen.
(3) <b>Bongo Cat</b> (un juego "idle" que corre en segundo plano) se reclasificó como no LS: infla los jugadores simultáneos sin ser un juego como servicio. Con eso desaparece el indicio, presentado en la versión anterior, de que los rivales pierden jugadores de forma persistente cuando el entrante se queda.
(4) Una alerta temprana con datos mensuales no supera a una regla simple (ver sección 7).</div>

<h2>1. La masa de jugadores LS</h2>
<figure><img alt="Jugadores simultáneos por segmento" src="{f1}"><figcaption>Promedio mensual de jugadores simultáneos por segmento, suma entre juegos. LS núcleo = juegos cuyo modelo de servicio es el producto (CS2, Dota 2, PUBG, Apex...). LS extendido = servicio más débil o híbrido (deportes anuales, juegos de combate con pase de batalla, co-op con temporadas) más una regla automática para juegos pequeños.</figcaption></figure>
<figure><img alt="Participación LS" src="{f2}"><figcaption>Participación de los juegos LS en la actividad simultánea total de la muestra. La definición estricta y la amplia muestran la misma tendencia.</figcaption></figure>
<div class="scroll"><table>
<tr><th>Octubre</th><th class='n'>Total (M)</th><th class='n'>LS (M)</th><th class='n'>Particip. LS</th><th class='n'>LS núcleo</th><th class='n'># LS ≥1k</th><th class='n'>Top 5 Steam</th><th class='n'>HHI Steam</th></tr>
{''.join(oct_rows)}</table></div>

<h2>2. ¿Quién sostiene esa masa?</h2>
<figure><img alt="Antigüedad de la masa LS" src="{f3}"><figcaption>Masa LS según el año de lanzamiento del juego. Un juego se asigna a su año de lanzamiento original en Steam (CS2 conserva el de CS:GO, 2012).</figcaption></figure>
<p>Los tres juegos LS más grandes concentran el {pct(last['ls_top3_share_of_ls'])} de la masa LS en oct-2026, frente a {pct(first_oct['ls_top3_share_of_ls'])} en oct-2018. Sin esos tres, la masa LS pasó de {es(first_oct['ls_broad_ex_top3']/1e6,2)} a {es(last['ls_broad_ex_top3']/1e6,2)} millones.</p>
<div class="tables">{top_table(2018)}{top_table(2022)}{top_table(2026)}</div>
<figure><img alt="Concentración" src="{f4}"><figcaption>Concentración. El top 5 de todo Steam cae de {pct(first_oct['top5_share_all'])} a {pct(last['top5_share_all'])} y el HHI de {es(first_oct['hhi_all'],0)} a {es(last['hhi_all'],0)}: el mercado se abre en general, y dentro de LS hay menos dependencia de 3 juegos.</figcaption></figure>

<h2>3. Entrada, retención y supervivencia</h2>
<figure><img alt="Cantidad de juegos GaaS" src="{f5}"><figcaption>Cantidad de juegos LS con al menos 1.000 y 10.000 jugadores promedio por mes. Más competidores relevantes, pero el crecimiento se aplana desde 2025.</figcaption></figure>
<p>Para medir la entrada sin quedarnos solo con los juegos que ya triunfaron, usamos una muestra aleatoria ponderada de todos los lanzamientos 2018-2025 (≈{es(rc['est_population'],0)} en la población; {es(rc['n_sampled'],0)} muestreados, {pct(rc['delisted_share_of_sample'])} de ellos retirados de la tienda). Un juego sin historial en SteamCharts cuenta como lanzamiento sin audiencia: {pct(rc['no_record_share_weighted'])} de los lanzamientos.</p>
<figure><img alt="Tracción y permanencia por grupo" src="{f7}"><figcaption>Probabilidad de alcanzar 1.000 jugadores promedio en los tres primeros meses y de mantenerlos al mes 12, con intervalo de confianza del 95% (bootstrap estratificado). LS = lista curada o regla automática (online y gratuito/MMO).</figcaption></figure>
<p>Lograr tracción es igual de raro para un LS ({pct(eg.loc['LS','reach1k'],1)}) que para otro juego online ({pct(eg.loc['Online no LS','reach1k'],1)}); la diferencia está en la permanencia: entre los que la logran, {pct(eg.loc['LS','alive12_given_reach1k'])} de los LS sigue con ≥ 1.000 jugadores al mes 12, contra {pct(eg.loc['Online no LS','alive12_given_reach1k'])} de los online no LS.</p>
<figure><img alt="Supervivencia" src="{f6}"><figcaption>Kaplan-Meier ponderado entre lanzamientos con ≥ 1.000 jugadores promedio en sus tres primeros meses. Evento de fracaso: caer por debajo del 20% de la base de lanzamiento. Supervivencia a 12 meses: LS {pct(rc['km']['LS']['S12'])} (n={rc['km']['LS']['n']}), online no LS {pct(rc['km']['Online no LS']['S12'])} (n={rc['km']['Online no LS']['n']}), resto {pct(rc['km']['Otros']['S12'])} (n={rc['km']['Otros']['n']}).</figcaption></figure>
<figure><img alt="Lanzamientos LS por año" src="{f8}"><figcaption>Lanzamientos LS por año y los que alcanzan 1.000 jugadores (estimación ponderada). Se lanzan más juegos LS cada año, pero la proporción que prospera casi no cambia.</figcaption></figure>
<p>Robustez: solo con los juegos de la lista curada (≥ 500 reseñas, sin ponderar), la supervivencia a 12 meses es {pct(res[f'{LS}_S12'])}; con la regla automática, {pct(res[f'{prox}_S12'])}. El resultado no depende de mi lista. Una medida distinta, la retención relativa a 12 meses de los LS curados con ≥ 1.000 jugadores al lanzamiento (jugadores del mes 12 sobre el pico inicial), sí cae entre cohortes ({pct(ly['2021']['ret12_median'])} en 2021, {pct(ly['2024']['ret12_median'])} en 2024, {pct(ly['2025']['ret12_median'])} en 2025). En paralelo, el pico de lanzamiento mediano de esos juegos subió de ≈{es(base_by_year[2018],0)} jugadores (2018) a ≈{es(base_by_year[2024],0)} (2024): la retención relativa baja porque los picos son más altos, no porque desaparezca la audiencia absoluta. Con {ncoh_txt} juegos por cohorte, es indicativo.</p>

<h2>4. ¿Expansión o sustitución? Estudio de eventos</h2>
<p>Cuando sale un juego grande, ¿Steam suma jugadores o se los saca a otros juegos? Con {esr['n_events_candidate']} lanzamientos 2019-2025 que superaron 15.000 jugadores promedio en sus primeros tres meses ({esr['n_ls']} LS y {esr['n_nonls']} no LS) medimos tres cosas. Los datos son mensuales y por juego, no por usuario: vemos flujos entre juegos, no a las mismas personas.</p>
<figure><img alt="Respuesta del resto de Steam" src="{f9}"><figcaption>Cambio acumulado de los jugadores del resto de Steam (sin estacionalidad) por cada jugador que suma el juego nuevo, con IC del 95%. Regresión de rezagos distribuidos en primeras diferencias, errores agrupados por lanzamiento ({ag_ls['n_events']} LS y {ag_no['n_events']} no LS).</figcaption></figure>
<p><b>Casi no hay expansión neta.</b> Juntando los {het['Todos']['n_events']} lanzamientos grandes, por cada 100 jugadores que suma el juego nuevo el resto de Steam pierde {es(-het['Todos']['cum3']*100,0)} acumulados a tres meses (IC 95%: {es(-(het['Todos']['cum3']+1.96*het['Todos']['cum3_se'])*100,0)} a {es(-(het['Todos']['cum3']-1.96*het['Todos']['cum3_se'])*100,0)}). Para los LS solos el punto es parecido ({es(-ag_ls['cum'][3]*100,0)}; {es(-ag_ls['coef'][0]*100,0)} ya en el mismo mes) pero el intervalo es más ancho ({es(-ag_ls_c3[1]*100,0)} a {es(-ag_ls_c3[0]*100,0)}); los superventas no LS dan {es(-ag_no['cum'][3]*100,0)} ({es(-ag_no_c3[1]*100,0)} a {es(-ag_no_c3[0]*100,0)}). Es compatible con que la atención es el recurso escaso: la mayor parte de los jugadores del juego nuevo viene de otros juegos de Steam, y poco es gente nueva o que vuelve a conectarse.</p>
<figure><img alt="Rivales frente a control" src="{f10}"><figcaption>Cambio porcentual de los jugadores de los {K_RIVALS} juegos más parecidos por etiquetas (rivales) frente a juegos sin etiquetas en común (control), respecto de los meses -6 a -2. LS: {esr['n_did_events']['LS']} lanzamientos; no LS: {esr['n_did_events']['No LS']}. Banda: IC 95% (bootstrap por lanzamiento). Antes del lanzamiento los rivales de los LS ya venían algo por debajo del control.</figcaption></figure>
<p><b>Los rivales directos pierden poco y por poco tiempo.</b> Con efectos fijos por lanzamiento, los rivales de un LS nuevo pierden {es(-rv_ls['coef'][0]*100,0)} jugadores por cada 100 del juego nuevo en el mismo mes (IC 95%: {es(-rv_ls_c0[1]*100,0)} a {es(-rv_ls_c0[0]*100,0)}; p = {es(rv_ls['p'][0],2)}), y el efecto se revierte en los meses siguientes: a tres meses, el cambio acumulado de los rivales es de {rv_ls['cum'][3]*100:+.0f} jugadores por cada 100 del entrante, sin pérdida neta. Los rivales de un superventas no LS no pierden ({es(rv_no['coef'][0]*100,0)} por cada 100). La mayor parte de la sustitución agregada viene de juegos no parecidos: la competencia es por el tiempo de juego en general, no solo dentro del subgénero.</p>
<figure><img alt="Persistencia del efecto" src="{f11}"><figcaption>Rivales frente a control en tres momentos, según si el juego LS nuevo conserva o pierde su audiencia entre los meses 1-3 y 10-12. Muestras chicas.</figcaption></figure>
<p><b>Rebote.</b> Cuando el juego nuevo pierde más de la mitad de su pico (n={ls_fade['n']}), los rivales terminan en {es(ls_fade['D_late']*100,0)}% frente al control (IC {es(ls_fade['D_late_lo']*100,0)}% a {es(ls_fade['D_late_hi']*100,0)}%); cuando conserva su audiencia (n={ls_keep['n']}), en {es(ls_keep['D_late']*100,0)}% (IC {es(ls_keep['D_late_lo']*100,0)}% a {es(ls_keep['D_late_hi']*100,0)}%). No hay diferencia detectable: con {ls_keep['n']} entrantes que se quedan, el contraste no tiene potencia. Lo que sí se ve es que la pérdida de los rivales no se acumula en el tiempo.</p>
<div class="box warn"><b>Cómo leer este bloque.</b> (i) Son flujos agregados mensuales: no podemos asegurar que sean las mismas personas ni medir semanas. (ii) El mes del lanzamiento es parcial. (iii) Los rivales se definen con las 7 etiquetas más votadas de cada juego, un criterio imperfecto. (iv) Hay tendencias previas en los rivales de los LS, por eso la regresión usa efectos fijos por lanzamiento en lugar de comparar contra un único mes. (v) Estimaciones con pocos lanzamientos y errores agrupados; los intervalos son anchos. Esto es asociación temporal, no efecto causal puro. Mide cómo reaccionan los jugadores de los incumbentes, no sus decisiones (H5).</div>

<h3>¿Los grandes éxitos expanden el mercado?</h3>
<p>Si los fenómenos verdaderos trajeran gente nueva, el grupo de lanzamientos grandes o el de los que conservan su audiencia debería acercarse a 0. Los lanzamientos grandes (≥ 100.000 jugadores al inicio) sustituyen tanto como el resto. Los que conservan su audiencia dan un punto estimado de expansión (pérdida negativa), pero con un intervalo tan ancho que no permite concluir nada (pocos eventos y casi sin variación de jugadores después del lanzamiento). Excluir los sucesores de franquicia (secuelas, ediciones anuales, remasterizaciones) no cambia el resultado.</p>
<div class="scroll"><table><tr><th>Grupo de lanzamientos</th><th class='n'>Eventos</th><th class='n'>Jugadores que pierde el resto de Steam por cada 100 del juego nuevo (3 meses)</th><th class='n'>IC 95%</th></tr>
{het_rows}</table></div>

<h2>5. Congestión por subgénero</h2>
<p>¿Dónde está saturada la entrada? Para cada etiqueta de Steam medimos la oferta (lanzamientos por año 2023-2025, estimación ponderada), la demanda (jugadores simultáneos promedio de 2025 en juegos con esa etiqueta) y el resultado de los lanzamientos 2018-2025. La congestión es la oferta por cada 1.000 jugadores de demanda.</p>
<figure><img alt="Congestión por subgénero" src="{f12}"><figcaption>Cada punto es una etiqueta de Steam con al menos 150 lanzamientos muestreados y 20.000 jugadores de demanda ({len(cg)} etiquetas). Tamaño: demanda 2025. Correlación entre log(congestión) y supervivencia: {es(cg_corr,2)}.</figcaption></figure>
<p>Los subgéneros más congestionados (plataformas 2D, novelas visuales, aventuras gráficas) tienen decenas de lanzamientos por año por cada 1.000 jugadores y casi ningún lanzamiento sobrevive con 1.000 jugadores. Los menos congestionados (supervivencia, FPS, MMO, construcción) tienen mucha demanda por lanzamiento. Pero baja congestión no es lo mismo que oportunidad: en FPS o supervivencia más del 60% de la demanda está en juegos anteriores a 2018, y la tasa de éxito sigue siendo baja. La correlación negativa es en parte mecánica (más demanda por juego facilita llegar a 1.000 jugadores).</p>
<div class="scroll"><table><tr><th>Etiqueta</th><th class='n'>Congestión</th><th class='n'>Lanzam./año</th><th class='n'>Demanda (miles)</th><th class='n'>Vivos al mes 12</th><th class='n'>Demanda en juegos pre-2018</th></tr>
{cg_rows}</table></div>

<h2>6. Cómo leer esto: límites</h2>
<div class="box warn"><b>Sesgos que quedan.</b>
(i) Los juegos retirados que no figuran en el dataset de Hugging Face (por ejemplo Concord) siguen ausentes: las tasas de éxito son una cota superior.
(ii) La lista curada (núcleo y extendido) es juicio mío y se armó mirando juegos conocidos; la regla automática lo mitiga, pero clasifica mal algunos casos.
(iii) Los {ncoh_txt} juegos por cohorte curada son pocos: la comparación por año es indicativa.
Corregido respecto a la versión anterior: la cola larga y los retirados que estaban en el dataset ya se incluyen con pesos de muestreo.</div>
<div class="box"><b>Qué mide y qué no.</b> Jugadores simultáneos promedio por mes (SteamCharts) sumados entre juegos: es actividad en juego en Steam, no usuarios únicos, ingresos, ni ventas. Consolas, móviles, Epic y launchers propios quedan afuera (Fortnite, LoL y Valorant no están). Las categorías de Steam son las actuales, aplicadas hacia atrás.
La participación de 2018 es de una muestra con menos juegos que la de 2026 ({es(first_oct['games'],0)} vs {es(last['games'],0)} juegos con datos en octubre), por eso la masa total de la muestra crece también por cobertura.</div>
<div class="box"><b>Definición de LS.</b> Juego operado como servicio continuo: juego online persistente, hoja de ruta de contenido y monetización posterior a la compra. Núcleo (A): {res['classification_counts'].get('A',0)} juegos; extendido (B): {res['classification_counts'].get('B',0)}; regla automática (online + gratuito/MMO) para juegos fuera del top 400: {res['classification_counts'].get('proxy',0)}. Lista completa y criterio en <code>src/labels.py</code>; clasificación de cada juego en <code>data/processed/analysis/classification.csv</code>.</div>

<h2>7. Próximos pasos</h2>
<p><b>Ideas evaluadas y descartadas por ahora.</b> Una alerta temprana entrenada con los meses 0-2 (lanzamientos 2018-2022, validada en 2023-2025, n={ew['n_test']}) llega a un AUC de {es(ew['auc_model'],2)}, igual que la regla simple "jugadores del mes 2 / pico de lanzamiento" ({es(ew['auc_naive_m2_base'],2)}): con datos mensuales el modelo no agrega información; haría falta resolución diaria.</p>
<p>H4 y H5 (incentivos y competencia estratégica) requieren datos de costos e ingresos: el siguiente paso es calibrar el modelo de inversión E[Π] = pV − (1−p)L − C con reportes públicos (EA, Take-Two, Ubisoft). La probabilidad p sale de este trabajo: ≈{pct(eg.loc['LS','alive12'],1)} de los lanzamientos LS sostiene 1.000 jugadores un año después. Luego, un modelo de entrada tipo Stackelberg con efectos de red. Para H2 falta una fuente más completa de juegos retirados.</p>
<p style="color:var(--muted);font-size:13px">Fuentes: SteamCharts (historial mensual), Steam Store (marco de juegos), dataset FronkonGames en Hugging Face (categorías, cc-by-4.0). Código y datos: <code>live-service-paradox/</code>.</p>
</main></body></html>"""
    if WRITE_HTML:
        (OUT / "live_service_report.html").write_text(page, encoding="utf-8")
    print("figures written:", OUT / "latex" / "figs")


if __name__ == "__main__":
    main()
