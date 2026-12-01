# PRO-001 · The market for games as a service

Why do publishers keep entering a games-as-a-service (GaaS) market where almost every launch fails? This study measures concentration, entry and survival on Steam between 2012 and 2026 and explains the pattern with a contest model calibrated to the data.

Outputs, in Spanish and English:

- Technical paper ([ES](../docs/gaas/paper.pdf), [EN](../docs/gaas/paper_en.pdf))
- Short report ([ES](../docs/gaas/informe.pdf), [EN](../docs/gaas/informe_en.pdf))
- Interactive page ([`docs/gaas/`](../docs/gaas/))

## Main results

- Concurrent players in GaaS doubled between 2018 and 2026 (1.8 to 3.8 million) while their share of Steam fell from 67% to 49%. Two thirds of those players are in games launched before 2018.
- GaaS launches almost doubled (about 525 to 990 per year), and only about 2.7% still have 1,000 players a year later. That rate did not change over the period.
- There is little net market expansion. For every 100 players a large launch gains, the rest of Steam loses about 75 (95% interval 35 to 115). Direct rivals lose about 17 in the launch month and do not recover them within the year.
- Leaders are persistent. The most played GaaS is still first a year later 77% of the time, against 15% outside GaaS. A top-10 position is worth about 3.1 years of revenue.
- A Tullock contest calibrated to these figures gives an expected profit close to zero for each large entrant. Entry is individually rational and collectively dissipative, a case of excess entry.

Results hold with an algorithmic classification of GaaS, alternative thresholds, a Cox model, data-driven lifecycle archetypes and trajectory-matched controls.

## Reproduce

Python 3.11 or later, and `pdflatex` (TeX Live or MiKTeX) for the PDFs.

```
pip install -r requirements.txt
python run_all.py
```

With the processed data in `data/processed`, this rebuilds every figure, the four documents and the web page. To download all the data again and rerun the full analysis (several hours, every collector resumes where it stopped), first save the `train.parquet` file of the FronkonGames Steam dataset on Hugging Face as `data/raw/hf_fronkongames/train.parquet`, then run

```
python run_all.py --collect
```

## Layout

| Path | Contents |
|---|---|
| `src/collect_*.py` | Collectors for the Steam Store, SteamCharts and the Steam News API |
| `src/build_dataset.py`, `ingest_hf.py`, `launch_dates.py`, `make_census.py`, `make_universe2.py` | Analysis tables, effective launch dates and the weighted sampling design of launches |
| `src/labels.py`, `service_index.py` | Hand-labelled GaaS list and the algorithmic classification |
| `src/analyze.py`, `analyze_cohorts.py` | Concentration, shares, entry and weighted survival |
| `src/event_study.py`, `defense.py` | Expansion versus substitution, matched-control difference-in-differences, reaction of leaders |
| `src/congestion.py`, `robustness.py`, `dynamics.py`, `early_warning.py` | Niche congestion, robustness checks, persistence of leaders and the contest model |
| `src/report.py`, `figs_*.py`, `figlang.py` | Figures, with English labels through `figlang_en.json` |
| `src/numbers_doc.py`, `paper*.py`, `informe*.py` | Single source of every number quoted and the generators of the documents |
| `src/make_site.py`, `site_template.html` | The interactive page |
| `data/processed/` | Analysis tables, and in `analysis/` every result cited in the documents |

Data sources and caveats are in [DATA.md](DATA.md).

## Scope

Steam (PC) only, with monthly aggregates per game and no user-level data. The estimates are associations, not pure causal effects. Success rates are an upper bound because some delisted games are missing.

Tobías Andrés Casco · Prometeo · 2026
