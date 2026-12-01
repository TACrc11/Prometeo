"""Rebuild the whole study in order."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = [sys.executable, "-W", "ignore"]

COLLECT = [
    ["src/collect_catalog_store.py"],
    ["src/build_dataset.py"], ["src/ingest_hf.py"], ["src/make_census.py"],
    ["src/collect_charts.py", "--appid-file", "data/processed/census_hf_appids.txt", "--limit", "10500"],
    ["src/collect_charts.py", "--appid-file", "data/processed/census_frame_appids.txt"],
    ["src/build_dataset.py"], ["src/launch_dates.py"], ["src/make_universe2.py"],
    ["src/collect_charts.py", "--appid-file", "data/processed/universe2_appids.txt"],
    ["src/collect_news.py", "--top", "3000"],
    ["src/collect_news_full.py", "--top", "1200"],
]
ANALYSIS = [
    ["src/build_dataset.py"], ["src/ingest_hf.py"], ["src/launch_dates.py"],
    ["src/analyze.py"], ["src/analyze_cohorts.py"], ["src/event_study.py"],
    ["src/congestion.py"], ["src/early_warning.py"], ["src/service_index.py"],
    ["src/robustness.py"], ["src/dynamics.py"], ["src/defense.py"],
]
FIGURES = [["src/report.py"], ["src/figs_extra.py"], ["src/figs_dynamics.py"], ["src/figs_brief.py"]]
DOCS = [["src/paper.py"], ["src/informe.py"], ["src/paper_en.py"], ["src/informe_en.py"]]
PDFS = (("paper", "live_service_paper.pdf"), ("informe", "live_service_informe.pdf"),
        ("paper_en", "live_service_paper_en.pdf"), ("informe_en", "live_service_informe_en.pdf"))


def run(step, env=None):
    print(">>", " ".join(step), flush=True)
    subprocess.run(PY + step, cwd=ROOT, check=True, env=env)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--collect", action="store_true", help="re-download raw data first")
    args = ap.parse_args()
    analysis = ANALYSIS
    if not args.collect and not (ROOT / "data" / "raw" / "steamcharts").is_dir():
        print("data/raw not found: rebuilding figures, documents and site from data/processed "
              "(run with --collect for the full pipeline)")
        analysis = []
    for step in (COLLECT if args.collect else []) + analysis + FIGURES:
        run(step)
    en = dict(os.environ, FIG_LANG="en")
    for step in FIGURES:
        run(step, env=en)
    for step in DOCS:
        run(step)
    tex = ROOT / "reports" / "latex"
    if not shutil.which("pdflatex"):
        print("pdflatex not found: compile the four .tex files in reports/latex manually")
        run(["src/make_site.py"])
        return
    for doc, out in PDFS:
        for _ in range(3):
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{doc}.tex"], cwd=tex,
                           check=True, stdout=subprocess.DEVNULL)
        shutil.copy(tex / f"{doc}.pdf", ROOT / "reports" / out)
        print("PDF:", ROOT / "reports" / out)
    run(["src/make_site.py"])


if __name__ == "__main__":
    main()
