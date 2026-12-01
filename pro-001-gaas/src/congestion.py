"""Congestion by sub-genre (Steam tag) - where entry is crowded and where it is not."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import launch_dates
from common import PROCESSED, RAW

OUT = PROCESSED / "analysis"
MIN_SAMPLED = 150
MIN_DEMAND = 20_000
STRUCTURAL = {"Singleplayer", "Multiplayer", "Indie", "Casual", "Action", "Adventure", "2D", "3D",
              "Early Access", "Free to Play", "Great Soundtrack", "Atmospheric", "Colorful", "Cute",
              "Family Friendly", "First-Person", "Third Person", "Pixel Graphics", "Realistic",
              "Fantasy", "Sci-fi", "Funny", "Story Rich", "Exploration", "Difficult", "Relaxing",
              "Anime", "Stylized", "Cartoony", "Retro", "Female Protagonist", "Mature",
              "Controller", "Co-op", "Online Co-Op", "PvP", "Competitive", "Open World", "Simulation",
              "Strategy", "RPG", "Sports", "Racing", "Violent", "Gore", "Nudity", "Sexual Content",
              "Dark", "Horror", "Psychological Horror", "Survival Horror", "Comedy", "Hand-drawn",
              "Minimalist", "Old School", "Classic", "Arcade", "Shooter", "Puzzle", "Platformer"}


def main() -> None:
    names = {int(d["tagid"]): d["name"] for d in json.loads((RAW / "steam_tags" / "populartags_english.json").read_text(encoding="utf-8"))}
    fr = pd.read_parquet(PROCESSED / "frame.parquet")[["appid", "tagids"]]
    tags = fr.set_index("appid")["tagids"].fillna("").str.split("|").apply(lambda xs: [names.get(int(x)) for x in xs if x.isdigit() and int(x) in names])

    act = pd.read_parquet(PROCESSED / "game_activity_monthly.parquet")
    d25 = act[(act["month"] >= "2025-01-01") & (act["month"] <= "2025-12-01")].groupby("app_id")["avg_players"].mean()
    ld = launch_dates.get()
    old = set(ld.index[ld < "2018-01-01"])

    c = pd.read_csv(OUT / "cohort_weighted.csv")
    c = c[c["appid"].isin(tags.index)].copy()
    c["reach1k"] = c["baseline"] >= 1000
    c["alive12"] = c["m12"] >= 1000
    c["recent"] = c["year"].between(2023, 2025)
    c["tags"] = c["appid"].map(tags)
    ce = c.explode("tags").dropna(subset=["tags"])

    dem = pd.DataFrame({"appid": d25.index, "players": d25.values})
    dem["tags"] = dem["appid"].map(tags)
    dem = dem.dropna(subset=["tags"]).explode("tags").dropna(subset=["tags"])
    dem["old"] = dem["appid"].isin(old)
    demand = dem.groupby("tags")["players"].sum()
    inc = dem[dem["old"]].groupby("tags")["players"].sum() / demand

    rows = []
    for t, g in ce.groupby("tags"):
        if len(g) < MIN_SAMPLED or t in STRUCTURAL:
            continue
        w = g["w"]
        g12 = g[g["m12"].notna()]
        rows.append({
            "tag": t, "n_sampled": len(g), "launches_per_year_23_25": float(g.loc[g["recent"], "w"].sum() / 3),
            "reach1k": float((g["reach1k"] * w).sum() / w.sum()),
            "alive12": float((g12["alive12"] * g12["w"]).sum() / g12["w"].sum()) if len(g12) else np.nan,
            "ls_share_launches": float((g["ls"] * w).sum() / w.sum()),
            "demand_2025": float(demand.get(t, 0.0)), "incumbency": float(inc.get(t, 0.0)),
        })
    df = pd.DataFrame(rows)
    df = df[df["demand_2025"] >= MIN_DEMAND].copy()
    df["congestion"] = df["launches_per_year_23_25"] / (df["demand_2025"] / 1000)
    df = df.sort_values("congestion", ascending=False)
    df.to_csv(OUT / "congestion_by_tag.csv", index=False)
    pd.set_option("display.width", 220)
    cols = ["tag", "n_sampled", "launches_per_year_23_25", "demand_2025", "congestion", "reach1k", "alive12", "incumbency", "ls_share_launches"]
    print(len(df), "tags")
    print(df[cols].round(3).head(15).to_string(index=False))
    print(df[cols].round(3).tail(15).to_string(index=False))
    print("corr(log congestion, alive12):", round(np.corrcoef(np.log(df["congestion"]), df["alive12"])[0, 1], 3))


if __name__ == "__main__":
    main()
