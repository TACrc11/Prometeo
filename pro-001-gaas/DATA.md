# Data

## Sources

| Source | Used for | Notes |
|---|---|---|
| SteamCharts, `/app/{id}` | Monthly average and peak concurrent players since 2012 | Third-party service that polls Steam every hour. Collected at a low request rate and cached |
| Steam Store search | Frame of 130,790 games with release date, price, review summary and tags | 100 rows per page |
| Steam Store `appdetails` | Type, release date, genres and categories | |
| Steam News API | Update history of the most played games | |
| FronkonGames Steam dataset (Hugging Face, CC BY 4.0) | Metadata and categories of 124,146 games | Snapshot of 2026-11-08 |
| Steam popular tags | Tag names | |

SteamDB was not used, since its terms forbid scraping.

Cut-off of the delivered version: SteamCharts history to October 2026 (downloaded 2026-11-23/24), Steam Store frame of 2026-11-23 and the Hugging Face snapshot of 2026-11-08.

## Coverage

SteamCharts history was requested for the games with the most reviews and for a stratified random sample of all launches of 2018–2025. Games without a SteamCharts page return HTTP 500 consistently. The share of those games rises as the number of reviews falls, and every game with at least 1,000 peak players has data, so the gaps do not bias the concentration results. In the survival analysis a game without history counts as a launch without audience.

## Definitions and caveats

- The indicator is concurrent activity on Steam. It is not monthly active users, revenue or sales.
- Monthly rows cover full calendar months, and the current month is dropped.
- The launch date of a game is the earliest of its store date, its Hugging Face date and its first month with at least 50 players and 10% of its maximum. This captures Early Access launches that the store lists under the 1.0 date.
- Idle desktop programs that run in the background are excluded from the GaaS list, since they inflate concurrent players.
- In the event study, launches with substantial activity before the official date are excluded, and franchise successors are tested separately.
- Games removed from the store are partly missing, so success rates are an upper bound.

`data/processed` holds derived tables (monthly aggregates per game and analysis results). The raw downloads are not included and are rebuilt with `python run_all.py --collect`.
