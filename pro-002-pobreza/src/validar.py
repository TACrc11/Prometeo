"""Compara la réplica con las cifras oficiales de INDEC."""
from __future__ import annotations

import glob
import re
import unicodedata
from pathlib import Path

import numpy as np
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pobreza as pb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "indec" / "cuadros_pobreza"
REP = ROOT / "reports"


def norm(x) -> str:
    s = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().lower()


def ultimo_xls() -> Path:
    def clave(p):
        m, a = re.search(r"_(\d\d)_(\d\d)\.xls$", p).groups()
        return int(a), int(m)
    return Path(max(glob.glob(str(RAW / "cuadros_informe_pobreza_*.xls")), key=clave))


def oficial_serie() -> pd.DataFrame:
    d = pd.read_excel(ultimo_xls(), "Cuadro 1", header=None)
    hdr = d.iloc[2]
    cols = {}
    for j, v in hdr.items():
        m = re.search(r"(1|2)\w*\.? semestre (\d{4})", norm(v))
        if m:
            cols[j] = (int(m.group(2)), int(m.group(1)))
    rows, bloque = [], None
    for i in range(len(d)):
        c0 = norm(d.iat[i, 0])
        if c0 in ("pobreza", "indigencia"):
            bloque = c0
        elif c0 in ("hogares", "personas") and bloque:
            for j, (a, s) in cols.items():
                rows.append({"anio": a, "semestre": s, "indicador": f"{bloque}_{c0}",
                             "oficial": float(d.iat[i, j])})
    return pd.DataFrame(rows)


def oficial_regiones() -> pd.DataFrame:
    x = ultimo_xls()
    out = []
    for hoja, ind in [("Cuadro 4.1", "pobreza"), ("Cuadro 4.2", "indigencia")]:
        d = pd.read_excel(x, hoja, header=None)
        for i in range(len(d)):
            n = norm(d.iat[i, 0])
            nombre = {"total 31 aglomerados urbanos": "Total", "gran buenos aires": 1, "cuyo": 42,
                      "noreste": 41, "noroeste": 40, "pampeana": 43, "patagonia": 44}.get(n)
            if nombre is not None and pd.notna(d.iat[i, 2]):
                out.append({"grupo": nombre, f"{ind}_hogares": float(d.iat[i, 2]),
                            f"{ind}_personas": float(d.iat[i, 6])})
    o = pd.DataFrame(out).groupby("grupo", sort=False).first().reset_index()
    return o


def main():
    REP.mkdir(exist_ok=True)
    can = pd.read_csv(pb.CANASTAS)
    of = oficial_serie()
    comps = []
    for modo in ("trimestre", "rezago"):
        f = pb.OUT / f"pobreza_semestral_{modo}.csv"
        r = pd.read_csv(f) if f.exists() else pb.main(modo)
        r = r.melt(id_vars=["anio", "semestre"], value_vars=[c for c in r.columns if c.startswith(("pobreza_", "indigencia_"))],
                   var_name="indicador", value_name="replica")
        m = of.merge(r, on=["anio", "semestre", "indicador"]).assign(canasta=modo)
        m["dif_pp"] = (m.replica.round(1) - m.oficial).round(1)
        comps.append(m)
    comp = pd.concat(comps)
    comp.to_csv(REP / "validacion_serie.csv", index=False)

    print("\nError absoluto (p.p., réplica redondeada a 1 decimal vs oficial)")
    resumen = (comp.groupby(["canasta", "indicador"]).dif_pp
                   .agg(media_abs=lambda s: s.abs().mean(), max_abs=lambda s: s.abs().max(),
                        exactos=lambda s: f"{(s == 0).sum()}/{len(s)}"))
    print(resumen.to_string())

    piv = comp[comp.canasta == "trimestre"].pivot_table(
        index=["anio", "semestre"], columns="indicador", values=["oficial", "dif_pp"])
    print("\nSerie (canasta del trimestre): oficial y diferencia en p.p.")
    print(piv.round(1).to_string())

    a, s = of[["anio", "semestre"]].drop_duplicates().iloc[-1]
    hog = pb.semestre(int(a), int(s), can, "trimestre")
    rep = pd.concat([pb.tasas(hog), pb.tasas(hog, "REGION")])
    ofr = oficial_regiones()
    reg = ofr.merge(rep, on="grupo", suffixes=("_oficial", "_replica"))
    reg["grupo"] = reg.grupo.map(lambda g: pb.REGIONES.get(g, g))
    cols = ["grupo"] + [f"{i}_{t}" for i in ("pobreza_personas", "pobreza_hogares",
                                              "indigencia_personas", "indigencia_hogares")
                        for t in ("oficial", "replica")]
    reg = reg[cols].round(1)
    reg.to_csv(REP / "validacion_regiones.csv", index=False)
    print(f"\nRegiones {int(s)}S{int(a)}")
    print(reg.to_string(index=False))


if __name__ == "__main__":
    main()
