"""Algorithmic live-service classification (no manual labels, same rule for every game)."""
from __future__ import annotations

import html
import json
import re

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

import launch_dates
from common import PROCESSED, RAW

OPS_CADENCE = 2.0
SVC_TAGS = {"Massively Multiplayer", "MMORPG", "Battle Royale", "Hero Shooter", "Extraction Shooter", "MOBA",
            "Looter Shooter", "PvP", "Competitive", "eSports", "Team-Based", "Trading Card Game", "Auto Battler",
            "Arena Shooter", "Card Battler"}
ONLINE_TAGS = {"MMORPG", "Massively Multiplayer", "PvP", "Online Co-Op", "Battle Royale"}
SVC_RE = re.compile(
    r"\bseason(s|al)?\b|battle ?pass|live[- ]service|road ?map|(regular|frequent|ongoing|constant|continuous|weekly|monthly)"
    r"\s+(content\s+)?updates|limited[- ]time\s+(event|mode)|\bevents?\b.{0,20}\brewards?|\branked\b|\bskins?\b|\bcosmetics?\b",
    re.I)


def strip_html(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", s or ""))


def build() -> pd.DataFrame:
    raw = pq.read_table(RAW / "hf_fronkongames" / "train.parquet",
                        columns=["appID", "short_description", "detailed_description"]).to_pandas()
    raw["appid"] = pd.to_numeric(raw["appID"], errors="coerce")
    raw = raw.dropna(subset=["appid"]).drop_duplicates("appid")
    raw["appid"] = raw["appid"].astype(int)
    txt = (raw["short_description"].fillna("") + " " + raw["detailed_description"].fillna("").map(strip_html))
    raw["svc_text"] = txt.str.contains(SVC_RE)

    hf = pd.read_parquet(PROCESSED / "hf_meta.parquet")[["appid", "categories", "genres", "price"]]
    hf["appid"] = hf["appid"].astype(int)
    names = {int(d["tagid"]): d["name"] for d in json.loads((RAW / "steam_tags" / "populartags_english.json").read_text(encoding="utf-8"))}
    fr = pd.read_parquet(PROCESSED / "frame.parquet")[["appid", "tagids", "price_cents"]]
    fr["tags"] = fr["tagids"].fillna("").str.split("|").apply(lambda xs: {names.get(int(x)) for x in xs if x.isdigit()} - {None})

    d = fr[["appid", "tags", "price_cents"]].merge(hf, on="appid", how="outer").merge(raw[["appid", "svc_text"]], on="appid", how="left")
    d["tags"] = d["tags"].apply(lambda x: x if isinstance(x, set) else set())
    cat, gen = d["categories"].fillna(""), d["genres"].fillna("")
    d["online"] = (cat.str.contains("Online PvP|Online Co-op|MMO|Cross-Platform Multiplayer") | gen.str.contains("Massively Multiplayer")
                   | d["tags"].apply(lambda t: bool(t & (ONLINE_TAGS | SVC_TAGS))))
    price0 = d["price"].fillna(d["price_cents"] / 100).fillna(-1).eq(0)
    d["f2p"] = price0 | gen.str.contains("Free To Play") | d["tags"].apply(lambda t: "Free to Play" in t)
    d["iap"] = cat.str.contains("In-App Purchases")
    d["svc_tag"] = d["tags"].apply(lambda t: bool(t & SVC_TAGS))
    d["svc_text"] = d["svc_text"].fillna(False).astype(bool)
    d["index"] = np.where(d["online"], d[["f2p", "iap", "svc_tag", "svc_text"]].sum(axis=1), 0)
    d["ls_algo"] = d["online"] & (d["f2p"] | d["iap"]) & (d["svc_tag"] | d["svc_text"])

    ld = launch_dates.get()
    cad = {}
    for f in (RAW / "news").glob("*.json"):
        j = json.loads(f.read_text(encoding="utf-8"))
        a = j["appid"]
        l0 = ld.get(a)
        if l0 is None or pd.isna(l0) or j.get("status") != 200:
            continue
        start = l0.timestamp()
        end = min((l0 + pd.DateOffset(months=24)).timestamp(), pd.Timestamp("2026-11-01").timestamp())
        months = max((end - start) / (30.44 * 86400), 1)
        n = sum(1 for x in j["items"] if start <= x["date"] <= end)
        cad[a] = n / months
    d["cadence"] = d["appid"].map(cad)
    d["ls_ops"] = d["online"] & (d["cadence"] >= OPS_CADENCE)
    d["ls_ops_or_algo"] = np.where(d["cadence"].notna(), d["ls_ops"], d["ls_algo"])
    return d.drop(columns=["tags"])


if __name__ == "__main__":
    d = build()
    d.to_parquet(PROCESSED / "service_index.parquet", index=False)
    print(f"games: {len(d):,}  online: {int(d['online'].sum()):,}  LS_algo: {int(d['ls_algo'].sum()):,}  "
          f"with cadence: {int(d['cadence'].notna().sum()):,}  LS_ops: {int(d['ls_ops'].sum()):,}")
