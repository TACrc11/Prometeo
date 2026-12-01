"""Figures for the dynamics section: fig16 dynamic contest, fig17 incumbent defense, fig18 throne persistence."""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import figlang
from common import PROCESSED, ROOT
from report import BASE, BLUE, B250, B600, INK2, MUTED, ORANGE

A = PROCESSED / "analysis"
FIG = figlang.figdir(ROOT)


def save(fig, n):
    figlang.localize(fig)
    fig.savefig(FIG / f"fig{n}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    import dynamics as dy
    r = json.loads((A / "results_dynamics.json").read_text())
    M_obs = r["dynamic"]["M_top10"]
    Ms = np.linspace(1, 8, 36)
    n, I0 = 8.97, 0.637
    st = [dy.entrant_outcome(n, I0, m) for m in Ms]
    df = [dy.stackelberg(n, I0, m) for m in Ms]
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.4))
    axs[0].plot(Ms, [o["total"] for o in st], color=BLUE, lw=2, label="Líder pasivo")
    axs[0].plot(Ms, [o["total"] for o in df], color=ORANGE, lw=2, label="Líder que se defiende")
    axs[0].plot(Ms, [o["y"] for o in df], color=ORANGE, lw=1.5, ls=(0, (4, 2)), label="Gasto de defensa")
    axs[1].plot(Ms, [o["profit"] * 100 for o in st], color=BLUE, lw=2)
    axs[1].plot(Ms, [o["profit"] * 100 for o in df], color=ORANGE, lw=2)
    for ax in axs:
        ax.axvline(M_obs, color=MUTED, lw=1, ls=(0, (4, 3)))
        ax.axvline(1, color=BASE, lw=1)
        ax.set_xlabel("Valor del primer puesto en años de renta (M)")
    axs[0].set_title("Gasto en el concurso (múltiplos de V)", fontsize=9.5, color=INK2, loc="left")
    axs[1].set_title("Beneficio esperado por entrante (% de V)", fontsize=9.5, color=INK2, loc="left")
    axs[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    save(fig, 16)

    d = pd.read_csv(A / "def_paths.csv")
    fig, ax = plt.subplots(figsize=(8.6, 3.3))
    for g, col, lab in (("LS", BLUE, "Rivales de lanzamientos GaaS"), ("No LS", MUTED, "Rivales de lanzamientos no GaaS")):
        x = d[(d["group"] == g) & (d["outcome"] == "d_n")]
        ax.fill_between(x["k"], x["lo"], x["hi"], color=col, alpha=0.13, lw=0)
        ax.plot(x["k"], x["mean"], color=col, lw=2, label=lab)
    ax.axhline(0, color=BASE, lw=1)
    ax.axvline(-0.5, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.set_xticks(range(-6, 7))
    ax.set_xlabel("Meses desde el lanzamiento del rival")
    ax.set_ylabel("Anuncios extra por mes\n(vs. propio nivel y control)")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    save(fig, 17)

    ks = ["1", "3", "5", "10"]
    ls = [r["persistence"][k]["annual_persistence"] * 100 for k in ks]
    nl = [r["persistence_nonLS"][k] * 100 for k in ks]
    fig, ax = plt.subplots(figsize=(8.6, 3.2))
    xx = np.arange(len(ks))
    b1 = ax.bar(xx - 0.18, ls, width=0.34, color=BLUE, label="Juegos como servicio")
    b2 = ax.bar(xx + 0.18, nl, width=0.34, color=MUTED, label="Resto de Steam")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.0f}%", ha="center", fontsize=8.5, color=INK2)
    ax.set_xticks(xx)
    ax.set_xticklabels([f"Top {k}" for k in ks])
    ax.set_ylabel("% que sigue en el top\nun año después")
    ax.set_ylim(0, 105)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax.grid(axis="x", visible=False)
    save(fig, 18)


if __name__ == "__main__":
    main()
