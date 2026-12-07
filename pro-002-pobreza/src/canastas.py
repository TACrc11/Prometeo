"""Serie mensual de canastas regionales (CBA, ICE, CBT por adulto equivalente)."""
from __future__ import annotations

import glob
import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "indec" / "cuadros_pobreza"
OUT = ROOT / "data" / "processed" / "canastas_regionales.csv"

MESES = {m: i + 1 for i, m in enumerate(
    ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
     "septiembre", "octubre", "noviembre", "diciembre"])}

REGION_COD = {"gran buenos aires": 1, "noroeste": 40, "noreste": 41, "cuyo": 42,
              "pampeana": 43, "patagonia": 44, "patagonica": 44}


def norm(x) -> str:
    s = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().lower()


def parse_sheet(d: pd.DataFrame, fname: str) -> pd.DataFrame:
    rows = []
    block = None
    year = None
    months: dict[int, int] = {}
    first = None
    for i in range(len(d)):
        c0 = norm(d.iat[i, 0]) if pd.notna(d.iat[i, 0]) else ""
        if c0.startswith("serie"):
            if "alimentaria" in c0:
                block = "cba"
            elif "inversa" in c0 or "engel" in c0:
                block = "ice"
            elif "total" in c0:
                block = "cbt"
            months = {}
            continue
        if c0 == "region":
            year = int(float(d.iat[i, 1]))
            continue
        mrow = {j: MESES[norm(d.iat[i, j])] for j in range(1, d.shape[1])
                if pd.notna(d.iat[i, j]) and norm(d.iat[i, j]) in MESES}
        if mrow:
            if first is None:
                first = (year, mrow)
            elif (year, mrow) != first:
                print(f"  aviso {fname}: bloque {block} rotulado {year}/{sorted(mrow.values())}, "
                      f"se usa {first[0]}/{sorted(first[1].values())}")
                year, mrow = first
            months = mrow
            continue
        if block and c0 in REGION_COD and months:
            for j, m in months.items():
                v = d.iat[i, j]
                if pd.notna(v) and str(v).strip() != "":
                    rows.append({"anio": year, "mes": m, "region": REGION_COD[c0],
                                 "region_nombre": c0, "serie": block, "valor": float(v),
                                 "fuente": fname})
    return pd.DataFrame(rows)


def main() -> pd.DataFrame:
    frames = []
    for f in sorted(glob.glob(str(RAW / "cuadros_informe_pobreza_*.xls"))):
        x = pd.ExcelFile(f)
        sheets = [s for s in x.sheet_names if "canasta" in s.lower() or s.strip() == "CBA y CBT"]
        if not sheets:
            print(f"sin hoja de canastas: {Path(f).name}")
            continue
        df = parse_sheet(x.parse(sheets[0], header=None), Path(f).name)
        print(f"{Path(f).name}: {len(df)} valores, {df[['anio','mes']].drop_duplicates().shape[0]} meses")
        frames.append(df)
    pdf16 = ROOT / "data" / "raw" / "indec" / "canastas_2s2016_pdf.csv"
    if pdf16.exists():
        p = pd.read_csv(pdf16).assign(fuente=pdf16.name)
        print(f"{pdf16.name}: {len(p)} valores (2S2016, desde PDF)")
        frames.insert(0, p)
    long = pd.concat(frames, ignore_index=True)
    wide = (long.pivot_table(index=["anio", "mes", "region"], columns="serie", values="valor",
                             aggfunc="first").reset_index())
    wide.columns.name = None
    wide = wide.sort_values(["anio", "mes", "region"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wide.to_csv(OUT, index=False)
    chk = (wide["cbt"] / (wide["cba"] * wide["ice"]) - 1).abs().max()
    print(f"-> {OUT.relative_to(ROOT)}: {len(wide)} filas; max |CBT/(CBA*ICE)-1| = {chk:.4f}")
    return wide


if __name__ == "__main__":
    main()
