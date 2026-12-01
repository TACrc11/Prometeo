"""Simple figures for the non-technical report (informe): funnel, substitution, congestion."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import figlang
from common import PROCESSED, ROOT
from report import BLUE, B250, B600, INK2, MUTED, ORANGE, SURF

A = PROCESSED / "analysis"
FIG = figlang.figdir(ROOT)


TAG_ES = {"2D Platformer": "Plataformas 2D", "Point & Click": "Aventura gráfica", "3D Platformer": "Plataformas 3D",
          "Multiple Endings": "Finales múltiples", "Action-Adventure": "Acción y aventura", "Visual Novel": "Novela visual",
          "Open World Survival Craft": "Supervivencia en mundo abierto", "Military": "Militar", "Third-Person Shooter": "Disparos en tercera persona",
          "FPS": "Disparos en primera persona", "War": "Guerra", "Turn-Based": "Por turnos", "Survival": "Supervivencia",
          "Character Customization": "Personalización de personaje", "Base Building": "Construcción de base", "Crafting": "Fabricación"}


def save(fig, name):
    figlang.localize(fig)
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def es(x, d=0):
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def main():
    eg = pd.read_csv(A / "entry_by_group.csv").set_index("group")
    ey = pd.read_csv(A / "entry_by_year.csv")
    ls = ey[ey["group"] == "LS"]
    th = json.loads((A / "results_theory.json").read_text())
    dy = json.loads((A / "results_dynamics.json").read_text())
    per_year = ls["est_launches"].mean()
    reach = (ls["est_launches"] * ls["reach1k"]).mean()
    big = th["n_entrants_per_year"]
    top10 = big * dy["p_big_ls_reaches_top10"]

    m = pd.read_csv(A / "monthly.csv", parse_dates=["month"])
    m = m[m["month"] >= "2018-01-01"]
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    ax.stackplot(m["month"], m["ls_broad"] / 1e6, (m["total_players"] - m["ls_broad"]) / 1e6,
                 colors=[BLUE, "#c9c8c0"], edgecolor=SURF, linewidth=1.2)
    last = m.iloc[-1]
    ax.text(m["month"].iloc[-1] + pd.Timedelta(days=25), last["ls_broad"] / 2e6, "Juegos como servicio", color=BLUE, va="center", fontsize=10)
    ax.text(m["month"].iloc[-1] + pd.Timedelta(days=25), (last["ls_broad"] + (last["total_players"] - last["ls_broad"]) / 2) / 1e6, "Resto de Steam", color=INK2, va="center", fontsize=10)
    ax.set_xlim(m["month"].iloc[0], m["month"].iloc[-1])
    ax.set_ylabel("Millones de jugadores conectados")
    import matplotlib.dates as mdates
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.subplots_adjust(right=0.78)
    save(fig, "figB0")

    labels = ["Se lanzan como juego como servicio", "Llegan a 1.000 jugadores", "Llegan a 15.000 jugadores", "Entran al top 10"]
    vals = [per_year, reach, big, top10]
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    cols = [B250, BLUE, B600, ORANGE]
    y = np.arange(len(vals))[::-1]
    ax.barh(y, vals, color=cols, height=0.62)
    for yi, v, lab in zip(y, vals, labels):
        ax.text(v + per_year * 0.01, yi, f"  {es(v, 0)} por año", va="center", fontsize=11, color=INK2)
        ax.text(-per_year * 0.01, yi, lab, va="center", ha="right", fontsize=11, color=INK2)
    ax.set_xlim(0, per_year * 1.18)
    ax.set_yticks([])
    ax.set_xticks([])
    for sp in ("left", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.grid(False)
    save(fig, "figB1")

    esr = json.loads((A / "results_event_study.json").read_text())
    total = -esr["aggregate_het"]["Todos"]["cum3"] * 100
    riv = -esr["matched"]["LS | real"]["cum"][3] * 100
    parts = [("de sus rivales directos", riv, BLUE), ("de otros juegos de Steam", total - riv, B250), ("jugadores nuevos o que vuelven", 100 - total, ORANGE)]
    fig, ax = plt.subplots(figsize=(8.6, 1.7))
    left = 0
    for lab, v, c in parts:
        ax.barh(0, v, left=left, color=c, height=0.55, edgecolor=SURF, linewidth=2)
        ax.text(left + v / 2, 0, f"{v:.0f}", ha="center", va="center", fontsize=12, color="white" if c != B250 else "#0b0b0b", fontweight="bold")
        ax.text(left + v / 2, -0.52, lab, ha="center", va="top", fontsize=9, color=INK2)
        left += v
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.0, 0.45)
    ax.axis("off")
    save(fig, "figB2")

    cg = pd.read_csv(A / "congestion_by_tag.csv")
    names = TAG_ES
    sel = pd.concat([cg.head(6), cg.tail(6)]).drop_duplicates("tag").sort_values("congestion")
    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    yy = np.arange(len(sel))
    colors = [ORANGE if c > 5 else BLUE for c in sel["congestion"]]
    ax.barh(yy, sel["congestion"], color=colors, height=0.62)
    ax.set_xscale("log")
    ax.set_yticks(yy)
    ax.set_yticklabels([names.get(t, t) for t in sel["tag"]], fontsize=9)
    for yi, (c, a) in enumerate(zip(sel["congestion"], sel["alive12"])):
        ax.text(c * 1.12, yi, f"{es(c, 2)}  ·  sobreviven {es(a * 100, 1)}%", va="center", fontsize=8.5, color=INK2)
    ax.set_xlim(0.08, 400)
    ax.set_xticks([0.1, 1, 10, 100])
    ax.set_xticklabels(["0,1", "1", "10", "100"])
    ax.minorticks_off()
    ax.set_xlabel("Lanzamientos por año por cada 1.000 jugadores del subgénero (escala logarítmica)")
    ax.grid(axis="y", visible=False)
    save(fig, "figB3")
    print("brief figures ok")


if __name__ == "__main__":
    main()
