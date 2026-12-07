"""Pobreza e indigencia por línea, replicando la metodología INDEC."""
from __future__ import annotations

import argparse
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EPH = ROOT / "data" / "raw" / "eph"
CANASTAS = ROOT / "data" / "processed" / "canastas_regionales.csv"
OUT = ROOT / "data" / "processed"

REGIONES = {1: "Gran Buenos Aires", 40: "Noroeste", 41: "Noreste", 42: "Cuyo",
            43: "Pampeana", 44: "Patagonia"}

_AE_MENORES = {
    0: (0.35, 0.35), 1: (0.37, 0.37), 2: (0.46, 0.46), 3: (0.51, 0.51),
    4: (0.55, 0.55), 5: (0.60, 0.60), 6: (0.64, 0.64), 7: (0.66, 0.66),
    8: (0.68, 0.68), 9: (0.69, 0.69), 10: (0.70, 0.79), 11: (0.72, 0.82),
    12: (0.74, 0.85), 13: (0.76, 0.90), 14: (0.76, 0.96), 15: (0.77, 1.00),
    16: (0.77, 1.03), 17: (0.77, 1.04)}
_AE_ADULTOS = [
    (18, 29, 0.76, 1.02), (30, 45, 0.77, 1.00), (46, 60, 0.76, 1.00),
    (61, 75, 0.67, 0.83), (76, 200, 0.63, 0.74)]


def adulto_equivalente(sexo: pd.Series, edad: pd.Series) -> pd.Series:
    """Sexo: 1 varón, 2 mujer (CH04). edad: años cumplidos (CH06, -1 = <1 año)."""
    edad = edad.clip(lower=0)
    varon = sexo.eq(1)
    ae = pd.Series(np.nan, index=edad.index)
    for e, (m, v) in _AE_MENORES.items():
        sel = edad.eq(e)
        ae[sel] = np.where(varon[sel], v, m)
    for lo, hi, m, v in _AE_ADULTOS:
        sel = edad.between(lo, hi)
        ae[sel] = np.where(varon[sel], v, m)
    if ae.isna().any():
        raise ValueError(f"{ae.isna().sum()} personas sin coeficiente AE")
    return ae


def _zip_path(anio: int, trim: int) -> Path:
    cands = [p for p in EPH.glob(f"EPH_usu_*{anio}_txt.zip")
             if re.search(rf"usu_{trim}(_|er_|do|er|to)", p.name)]
    if len(cands) != 1:
        raise FileNotFoundError(f"EPH {trim}T{anio}: {cands}")
    return cands[0]


def leer_individual(anio: int, trim: int) -> pd.DataFrame:
    cols = ["CODUSU", "ANO4", "TRIMESTRE", "NRO_HOGAR", "COMPONENTE", "REGION",
            "AGLOMERADO", "MAS_500", "CH04", "CH06", "ITF", "IPCF", "PONDIH", "PONDERA"]
    with zipfile.ZipFile(_zip_path(anio, trim)) as z:
        names = [n for n in z.namelist() if re.search(r"(individual|personas)[^/]*\.txt$", n, re.I)]
        if len(names) != 1:
            raise FileNotFoundError(f"{trim}T{anio}: archivo de personas ambiguo {names}")
        name = names[0]
        raw = z.read(name)
    df = pd.read_csv(io.BytesIO(raw), sep=";", usecols=lambda c: c.strip().upper() in cols,
                     decimal=",", low_memory=False, encoding="latin-1")
    df.columns = [c.strip().upper() for c in df.columns]
    for c in ["ITF", "IPCF"]:
        if df[c].dtype == object:
            df[c] = pd.to_numeric(df[c].str.replace(",", ".", regex=False), errors="coerce")
    return df


def canasta_trimestral(can: pd.DataFrame, anio: int, trim: int, modo: str) -> pd.DataFrame:
    meses = [3 * (trim - 1) + k for k in (1, 2, 3)]
    if modo == "rezago":
        idx = [(anio, m - 1) if m > 1 else (anio - 1, 12) for m in meses]
    else:
        idx = [(anio, m) for m in meses]
    sel = can.set_index(["anio", "mes"]).loc[idx].reset_index()
    if sel[["cba", "cbt"]].isna().any().any() or len(sel) != 18:
        raise ValueError(f"canastas incompletas para {trim}T{anio} ({modo})")
    return sel.groupby("region", as_index=False)[["cba", "cbt"]].mean()


def hogares_trimestre(anio: int, trim: int, can: pd.DataFrame, modo: str) -> pd.DataFrame:
    ind = leer_individual(anio, trim)
    ind = ind[(ind.NRO_HOGAR < 51) & (ind.COMPONENTE < 51)].copy()
    ind["AE"] = adulto_equivalente(ind.CH04, ind.CH06)
    edad = ind.CH06.clip(lower=0)
    ind["n_0_14"] = edad.le(14)
    ind["n_15_29"] = edad.between(15, 29)
    ind["n_30_64"] = edad.between(30, 64)
    ind["n_65"] = edad.ge(65)
    ind["miembros"] = 1
    hog = (ind.groupby(["CODUSU", "NRO_HOGAR"])
              .agg(ANO4=("ANO4", "first"), TRIMESTRE=("TRIMESTRE", "first"),
                   REGION=("REGION", "first"), AGLOMERADO=("AGLOMERADO", "first"),
                   MAS_500=("MAS_500", "first"), ITF=("ITF", "first"),
                   PONDIH=("PONDIH", "first"), PONDERA=("PONDERA", "first"),
                   miembros=("miembros", "sum"), AE=("AE", "sum"),
                   n_0_14=("n_0_14", "sum"), n_15_29=("n_15_29", "sum"),
                   n_30_64=("n_30_64", "sum"), n_65=("n_65", "sum"))
              .reset_index())
    c = canasta_trimestral(can, anio, trim, modo).rename(columns={"region": "REGION"})
    hog = hog.merge(c, on="REGION", how="left", validate="m:1")
    hog["LI"] = hog.AE * hog.cba
    hog["LP"] = hog.AE * hog.cbt
    hog["indigente"] = hog.ITF < hog.LI
    hog["pobre"] = hog.ITF < hog.LP
    return hog


def semestre(anio: int, sem: int, can: pd.DataFrame, modo: str = "trimestre") -> pd.DataFrame:
    trims = (1, 2) if sem == 1 else (3, 4)
    return pd.concat([hogares_trimestre(anio, t, can, modo) for t in trims], ignore_index=True)


def tasas(hog: pd.DataFrame, por: str | None = None) -> pd.DataFrame:
    h = hog[hog.PONDIH > 0].copy()
    h["wp"] = h.PONDIH * h.miembros
    grupos = [("Total", h)] if por is None else list(h.groupby(por))
    out = []
    for g, d in grupos:
        out.append({
            "grupo": g,
            "pobreza_hogares": 100 * np.average(d.pobre, weights=d.PONDIH),
            "pobreza_personas": 100 * np.average(d.pobre, weights=d.wp),
            "indigencia_hogares": 100 * np.average(d.indigente, weights=d.PONDIH),
            "indigencia_personas": 100 * np.average(d.indigente, weights=d.wp),
            "hogares_pobres_miles": d.PONDIH[d.pobre].sum() / 2 / 1e3,
            "personas_pobres_miles": d.wp[d.pobre].sum() / 2 / 1e3,
            "n_hogares_muestra": len(d)})
    return pd.DataFrame(out)


def semestres_disponibles(can: pd.DataFrame) -> list[tuple[int, int]]:
    res = []
    for anio in range(2016, 2027):
        for sem in (1, 2):
            trims = (1, 2) if sem == 1 else (3, 4)
            try:
                for t in trims:
                    _zip_path(anio, t)
                    canasta_trimestral(can, anio, t, "trimestre")
                res.append((anio, sem))
            except (FileNotFoundError, KeyError, ValueError):
                pass
    return res


def main(modo: str = "trimestre") -> pd.DataFrame:
    can = pd.read_csv(CANASTAS)
    filas = []
    for anio, sem in semestres_disponibles(can):
        try:
            hog = semestre(anio, sem, can, modo)
        except (KeyError, ValueError) as e:
            print(f"{sem}S{anio}: omitido ({e})")
            continue
        t = tasas(hog).assign(anio=anio, semestre=sem, canasta=modo)
        filas.append(t)
        r = t.iloc[0]
        print(f"{sem}S{anio}: pobreza {r.pobreza_personas:5.1f}% personas, {r.pobreza_hogares:5.1f}% hogares | "
              f"indigencia {r.indigencia_personas:4.1f}% / {r.indigencia_hogares:4.1f}%")
    res = pd.concat(filas, ignore_index=True)
    res.to_csv(OUT / f"pobreza_semestral_{modo}.csv", index=False)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--canasta", choices=["trimestre", "rezago"], default="trimestre")
    main(ap.parse_args().canasta)
