"""Lectura de la PNAD Contínua anual por visita (IBGE) y sus deflactores."""
from __future__ import annotations

import glob
import re
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "brasil" / "pnadc"
CACHE = ROOT / "data" / "processed"

VARS = ["Ano", "Trimestre", "UF", "UPA", "V1008", "V1014", "V1022", "V1032", "V2001",
        "V2003", "V2005", "V2007", "V2009", "VD5001", "VD5002", "VD5004", "VD5005",
        "VD5007", "VD5008",
        "VD4009", "VD4016", "V5001A2", "V5002A2", "V5003A2", "V5004A2", "V5005A2"]

REGIAO = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}


def visita(anio: int) -> int:
    return 5 if anio in (2020, 2021) else 1


def layout(anio: int, v: int) -> list[tuple[str, int, int]]:
    f = sorted(glob.glob(str(RAW / f"input_PNADC_{anio}_visita{v}*.txt")))[-1]
    txt = Path(f).read_text(encoding="latin-1")
    out = []
    for m in re.finditer(r"@(\d+)\s+(\w+)\s+\$?(\d+)\.", txt):
        pos, var, w = int(m.group(1)), m.group(2), int(m.group(3))
        if var in VARS:
            out.append((var, pos - 1, pos - 1 + w))
    faltan = set(VARS) - {v for v, *_ in out}
    if faltan:
        raise KeyError(f"{anio}: variables ausentes {faltan}")
    return out


def leer(anio: int) -> pd.DataFrame:
    v = visita(anio)
    cache = CACHE / f"pnadc_{anio}_v{v}.pkl"
    if cache.exists():
        return pd.read_pickle(cache)
    z = sorted(glob.glob(str(RAW / f"PNADC_{anio}_visita{v}_*.zip")))[-1]
    lay = layout(anio, v)
    with zipfile.ZipFile(z) as zf:
        name = [n for n in zf.namelist() if n.lower().endswith(".txt")][0]
        with zf.open(name) as fh:
            df = pd.read_fwf(fh, colspecs=[(a, b) for _, a, b in lay], names=[v for v, *_ in lay],
                             dtype=str, header=None)
    for c in df.columns:
        if c not in ("UPA",):
            df[c] = pd.to_numeric(df[c].str.strip(), errors="coerce")
    df["dom_id"] = df.UPA.astype(str) + "_" + df.V1008.astype(str) + "_" + df.V1014.astype(str)
    df["regiao"] = df.UF.astype(int).astype(str).str[0].map(REGIAO)
    CACHE.mkdir(parents=True, exist_ok=True)
    df.to_pickle(cache)
    return df


def deflactor(anio: int) -> pd.DataFrame:
    d = pd.read_excel(RAW / f"deflator_PNADC_{anio}.xls")
    return d[d.ano == anio].rename(columns={"trim": "Trimestre", "uf": "UF"})[["Trimestre", "UF", "CO1", "CO1e"]]
