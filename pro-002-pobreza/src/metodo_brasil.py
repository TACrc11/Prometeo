"""Pobreza argentina medida con el método brasileño (IBGE, Síntese de Indicadores Sociais)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pobreza as pb

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "data" / "raw" / "externos"
BR = ROOT / "data" / "raw" / "brasil" / "sis2026_renda" / "2_DISTRIBUICAO_RENDA"
OUT = ROOT / "data" / "processed"
REP = ROOT / "reports"

LINEAS_USD = {"us300": 3.00, "us420": 4.20, "us830": 8.30}
DIAS_MES = 365 / 12
PPA_BR_IBGE = 2.44983620


def ppa_2021(pais: str) -> float:
    d = json.load(open(EXT / "wb_ppp_consumo_privado.json"))[1]
    return [r["value"] for r in d if r["country"]["id"] == pais and r["date"] == "2021"][0]


def ipc_ar() -> pd.Series:
    d = pd.read_csv(EXT / "ipc_indec_nacional.csv", parse_dates=["indice_tiempo"])
    return pd.Series(d.iloc[:, 1].values, index=d.indice_tiempo.dt.to_period("M"))


def ipca_br() -> pd.Series:
    d = pd.DataFrame(json.load(open(EXT / "ipca_sidra.json"))[1:])
    return pd.Series(d.V.astype(float).values, index=pd.PeriodIndex(d.D3C, freq="M"))


def media_anual(s: pd.Series, anio: int) -> float:
    return s[pd.period_range(f"{anio}-01", f"{anio}-12", freq="M")].mean()


def lineas(anio: int, ppa: float, ipc: pd.Series) -> dict[str, float]:
    f = media_anual(ipc, anio) / media_anual(ipc, 2021)
    return {k: usd * ppa * DIAS_MES * f for k, usd in LINEAS_USD.items()}


def personas_trimestre(anio: int, trim: int) -> pd.DataFrame:
    ind = pb.leer_individual(anio, trim)
    ind = ind[(ind.NRO_HOGAR < 51) & (ind.COMPONENTE < 51)].copy()
    n = ind.groupby(["CODUSU", "NRO_HOGAR"]).COMPONENTE.transform("size")
    ind["rdpc"] = ind.ITF / n
    ind["edad"] = ind.CH06.clip(lower=0)
    return ind[["CODUSU", "NRO_HOGAR", "REGION", "AGLOMERADO", "edad", "rdpc", "PONDIH"]]


def anio_eph(anio: int, ipc: pd.Series, rezago: int = 0) -> pd.DataFrame:
    """Personas de los 4 trimestres, con ingreso a precios medios del año."""
    base = media_anual(ipc, anio)
    partes = []
    for t in (1, 2, 3, 4):
        p = personas_trimestre(anio, t)
        meses = pd.period_range(f"{anio}-{3*t-2:02d}", periods=3, freq="M") - rezago
        p["rdpc_real"] = p.rdpc * base / ipc[meses].mean()
        p["trimestre"] = t
        partes.append(p)
    return pd.concat(partes, ignore_index=True)


def wmediana(x: np.ndarray, w: np.ndarray) -> float:
    o = np.argsort(x)
    cw = np.cumsum(w[o])
    return x[o][np.searchsorted(cw, cw[-1] / 2)]


def tasas(p: pd.DataFrame, lin: dict[str, float]) -> dict[str, float]:
    p = p[p.PONDIH > 0]
    w = p.PONDIH.to_numpy(float)
    x = p.rdpc_real.to_numpy(float)
    res = {k: 100 * np.average(x < v, weights=w) for k, v in lin.items()}
    med = wmediana(x, w)
    res["mediana_50"] = 100 * np.average(x <= med / 2, weights=w)
    res["mediana"] = med
    return res


def brasil_oficial() -> pd.DataFrame:
    """IBGE, Tabela 2.17: Total y Urbana, proporción de personas por línea, 2012-2025."""
    x = pd.ExcelFile(BR / "Tabela 2.17 (PobrCarac_BR).xlsx")
    filas = []
    for hoja in [s for s in x.sheet_names if s.isdigit()]:
        d = x.parse(hoja, header=None)
        for i in range(len(d)):
            g = str(d.iat[i, 0]).strip()
            if g in ("Total", "Urbana", "0 a 14 anos", "15 a 29 anos", "60 anos ou mais"):
                filas.append({"anio": int(hoja), "grupo": g, "us300": d.iat[i, 2],
                              "us420": d.iat[i, 3], "us830": d.iat[i, 4], "mediana_50": d.iat[i, 5]})
    return pd.DataFrame(filas).drop_duplicates(["anio", "grupo"]).sort_values(["grupo", "anio"])


def pip(pais: str) -> pd.DataFrame:
    out = []
    for k, f in [("us300", "3"), ("us830", "8.3")]:
        d = pd.read_csv(EXT / f"pip_{pais}_{f}.csv")
        d = d[d.reporting_level == ("urban" if pais == "ARG" else "national")]
        out.append(d.set_index("reporting_year").headcount.rename(k) * 100)
    return pd.concat(out, axis=1).rename_axis("anio").reset_index()


def main():
    REP.mkdir(exist_ok=True)
    ipc, ipca = ipc_ar(), ipca_br()
    ppa_ar = ppa_2021("AR")

    lb = lineas(2025, PPA_BR_IBGE, ipca)
    print("Líneas Brasil 2025 (R$/mes): réplica "
          + ", ".join(f"{k} {v:.1f}" for k, v in lb.items()) + " | IBGE: 279,0 / 391,0 / 773,0")

    anios = [a for a in range(2017, 2027)
             if all(_existe(a, t) for t in (1, 2, 3, 4)) and pd.Period(f"{a}-12") in ipc.index]
    filas, edades = [], []
    for a in anios:
        lin = lineas(a, ppa_ar, ipc)
        for rez in (0, 1):
            p = anio_eph(a, ipc, rez)
            t = tasas(p, lin)
            filas.append({"anio": a, "deflactor": "trimestre" if rez == 0 else "rezago_1m",
                          **{f"linea_{k}": v for k, v in lin.items()}, **t})
            if rez == 0:
                for g, sel in [("0 a 14", p.edad <= 14), ("15 a 29", p.edad.between(15, 29)),
                               ("60 y más", p.edad >= 60)]:
                    edades.append({"anio": a, "grupo": g, **tasas(p[sel], lin)})
        r = filas[-2]
        print(f"{a}: línea US$8,30 = ${r['linea_us830']:,.0f}/mes | pobreza {r['us830']:.1f}% | "
              f"extrema {r['us300']:.1f}% | 50% mediana {r['mediana_50']:.1f}%")
    ar = pd.DataFrame(filas)
    ar.to_csv(OUT / "argentina_metodo_brasil.csv", index=False)

    br = brasil_oficial()
    br.to_csv(OUT / "brasil_oficial_ibge.csv", index=False)
    a0 = ar[ar.deflactor == "trimestre"].set_index("anio")
    comp = pd.DataFrame({
        "AR_urbano_us830": a0.us830, "BR_urbano_us830": br[br.grupo == "Urbana"].set_index("anio").us830,
        "BR_total_us830": br[br.grupo == "Total"].set_index("anio").us830,
        "AR_urbano_us300": a0.us300, "BR_urbano_us300": br[br.grupo == "Urbana"].set_index("anio").us300,
        "BR_total_us300": br[br.grupo == "Total"].set_index("anio").us300,
        "AR_mediana50": a0.mediana_50, "BR_urbano_mediana50": br[br.grupo == "Urbana"].set_index("anio").mediana_50,
    }).loc[2017:].astype(float).round(1)
    comp.index.name = "anio"
    comp.to_csv(REP / "comparativa_ar_br.csv")
    print("\nComparativa (% de personas, método IBGE)")
    print(comp.to_string())

    ed = pd.DataFrame(edades)
    ed_br = br[br.grupo.str.contains("anos")].assign(grupo=lambda d: d.grupo.str.replace(" anos ou mais", " y más").str.replace(" anos", ""))
    ec = ed.merge(ed_br, on=["anio", "grupo"], suffixes=("_AR", "_BR"))[["anio", "grupo", "us830_AR", "us830_BR", "us300_AR", "us300_BR"]]
    ec.round(1).to_csv(REP / "comparativa_edades.csv", index=False)

    pa = pip("ARG").set_index("anio")
    ctl = pd.DataFrame({"replica_us830": a0.us830, "PIP_us830": pa.us830,
                        "replica_us300": a0.us300, "PIP_us300": pa.us300}).dropna().round(1)
    ctl.to_csv(REP / "control_pip_argentina.csv")
    print("\nControl contra PIP del Banco Mundial (Argentina urbana)")
    print(ctl.to_string())
    sens = ar.pivot(index="anio", columns="deflactor", values="us830").round(1)
    print("\nSensibilidad al deflactor (US$8,30)")
    print(sens.to_string())

    iv = indec_vs_brasil()
    print("\nArgentina, % de personas: INDEC vs método Brasil")
    print(iv[["periodo", "INDEC_pobreza", "Brasil_pobreza_us830", "INDEC_indigencia",
              "Brasil_extrema_us300"]].round(1).to_string(index=False))


def media_periodo(s: pd.Series, anio: int, trims: tuple[int, ...]) -> float:
    meses = [pd.Period(f"{anio}-{3*t-2+k:02d}") for t in trims for k in range(3)]
    return s[meses].mean()


def indec_vs_brasil() -> pd.DataFrame:
    """Misma población, mismo semestre: cifra oficial INDEC vs método IBGE aplicado a la EPH."""
    ipc = ipc_ar()
    ppa = ppa_2021("AR")
    rep = pd.read_csv(OUT / "pobreza_semestral_trimestre.csv")
    of = pd.read_csv(REP / "validacion_serie.csv")
    of = of[of.canasta == "trimestre"].pivot_table(index=["anio", "semestre"], columns="indicador",
                                                   values="oficial")
    filas = []
    for (a, s), o in of.iterrows():
        trims = (1, 2) if s == 1 else (3, 4)
        if not all(_existe(a, t) for t in trims) or pd.Period(f"{a}-{3*trims[0]-2:02d}") not in ipc.index:
            continue
        base = media_periodo(ipc, a, trims)
        partes = []
        for t in trims:
            p = personas_trimestre(a, t)
            meses = pd.period_range(f"{a}-{3*t-2:02d}", periods=3, freq="M")
            p["rdpc_real"] = p.rdpc * base / ipc[meses].mean()
            partes.append(p)
        p = pd.concat(partes, ignore_index=True)
        f = base / media_anual(ipc, 2021)
        lin = {k: usd * ppa * DIAS_MES * f for k, usd in LINEAS_USD.items()}
        t = tasas(p, lin)
        r = rep[(rep.anio == a) & (rep.semestre == s)].iloc[0]
        filas.append({"periodo": f"{s}S{a}", "anio": a, "semestre": s,
                      "INDEC_pobreza": o.pobreza_personas, "Brasil_pobreza_us830": t["us830"],
                      "INDEC_indigencia": o.indigencia_personas, "Brasil_extrema_us300": t["us300"],
                      "replica_INDEC_pobreza": r.pobreza_personas,
                      "linea_brasil_us830_mes_persona": lin["us830"]})
    d = pd.DataFrame(filas)
    d.to_csv(REP / "indec_vs_metodo_brasil.csv", index=False)
    return d


def _existe(a: int, t: int) -> bool:
    try:
        pb._zip_path(a, t)
        return True
    except FileNotFoundError:
        return False


if __name__ == "__main__":
    main()
