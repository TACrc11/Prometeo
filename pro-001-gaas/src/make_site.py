"""One-page interactive site for non-experts -> reports/site/index.html."""
from __future__ import annotations

import json
import re
import shutil

import pandas as pd

from common import ROOT
from figs_brief import TAG_ES
from numbers_doc import A, J, collect

SITE = ROOT / "reports" / "site"
TEMPLATE = ROOT / "src" / "site_template.html"
SHORT = {"PUBG: BATTLEGROUNDS": "PUBG", "Tom Clancy's Rainbow Six Siege": "Rainbow Six Siege",
         "Grand Theft Auto V Legacy": "GTA V", "Grand Theft Auto V": "GTA V"}


def web(v: str) -> str:
    return v.replace(r"\,\%", "%").replace(r"\,", " ")


def clean(name: str) -> str:
    n = re.sub(r"[�™®]", "", str(name)).strip()
    return SHORT.get(n, n)


def site_data() -> dict:
    m = pd.read_csv(A / "monthly.csv", parse_dates=["month"])
    m = m[m["month"] >= "2018-01-01"]
    top = pd.read_csv(A / "top_ls_by_year.csv")
    t26 = top[top.year == 2026].head(10)
    ey = pd.read_csv(A / "entry_by_year.csv")
    ls = ey[ey["group"] == "LS"].sort_values("year")
    th, dy, esr = J("results_theory.json"), J("results_dynamics.json"), J("results_event_study.json")
    P, PN = dy["persistence"], dy["persistence_nonLS"]
    big = th["n_entrants_per_year"]
    funnel = [ls["est_launches"].mean(), (ls["est_launches"] * ls["reach1k"]).mean(), big, big * dy["p_big_ls_reaches_top10"]]
    total = round(-esr["aggregate_het"]["Todos"]["cum3"] * 100)
    riv = round(-esr["matched"]["LS | real"]["cum"][3] * 100)
    cg = pd.read_csv(A / "congestion_by_tag.csv")
    sel = pd.concat([cg.head(6), cg.tail(6)]).drop_duplicates("tag").sort_values("congestion", ascending=False)
    return {
        "monthly": [[d.strftime("%Y-%m"), round(a / 1e6, 3), round((t - a) / 1e6, 3)]
                    for d, a, t in zip(m["month"], m["ls_broad"], m["total_players"])],
        "top18": [clean(n) for n in top[top.year == 2018].head(10)["name"]],
        "top26": [clean(n) for n in t26["name"]],
        "kings": [[clean(n), round(v / 1000)] for n, v in zip(t26["name"].head(3), t26["avg_players"].head(3))],
        "years": [[int(y), round(n), round(r * 100, 1)] for y, n, r in zip(ls["year"], ls["est_launches"], ls["reach1k"])],
        "pers": [[f"Top {k}", round(P[k]["annual_persistence"] * 100), round(PN[k] * 100)] for k in ("1", "3", "5", "10")],
        "funnel": [round(v) for v in funnel],
        "sub": [riv, total - riv, 100 - total],
        "cong": [[TAG_ES.get(r.tag, r.tag), round(r.congestion, 2), round(r.alive12 * 100, 1),
                  round(r.ls_share_launches * 100), round(r.incumbency * 100), r.tag] for r in sel.itertuples()],
        "contest": {"n": th["n_entrants_per_year"], "I": th["I"]},
    }


def numbers(lang: str) -> dict:
    N = {k: web(v) for k, v in collect(lang).items() if not k.startswith("TAB_")}
    N["NENT"] = N["NENT"].removesuffix(",0").removesuffix(".0")
    for key, pdf in (("INFORME_PAGES", "live_service_informe.pdf"), ("PAPER_PAGES", "live_service_paper.pdf")):
        try:
            import pymupdf
            N[key] = str(len(pymupdf.open(ROOT / "reports" / pdf)))
        except Exception:
            N[key] = "varias" if lang == "es" else "several"
    return N


def main() -> None:
    html = TEMPLATE.read_text(encoding="utf-8")
    for lang, (o, c) in (("es", ("<<", ">>")), ("en", ("[[", "]]"))):
        for k, v in numbers(lang).items():
            html = html.replace(f"{o}{k}{c}", v)
    left = re.findall(r"<<[A-Z0-9_]+>>|\[\[[A-Z0-9_]+\]\]", html)
    assert not left, f"unfilled: {sorted(set(left))}"
    html = html.replace("/*__DATA__*/null", json.dumps(site_data(), ensure_ascii=False))
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "index.html").write_text(html, encoding="utf-8")
    for src, dst in (("live_service_informe.pdf", "informe.pdf"), ("live_service_paper.pdf", "paper.pdf"),
                     ("live_service_informe_en.pdf", "informe_en.pdf"), ("live_service_paper_en.pdf", "paper_en.pdf")):
        if (ROOT / "reports" / src).exists():
            shutil.copy(ROOT / "reports" / src, SITE / dst)
    print("wrote", SITE / "index.html")


if __name__ == "__main__":
    main()
