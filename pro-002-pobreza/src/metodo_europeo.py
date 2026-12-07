"""Método europeo (Eurostat, EU-SILC) aplicado a Argentina (EPH) y Brasil (PNAD Contínua)."""
from __future__ import annotations

import io
import re
import sys
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodo_brasil as mb
import pnadc
import pobreza as pb

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports"
PROC = ROOT / "data" / "processed"

ANIO_ANCLA = 2019
ANIOS_AR = list(range(2017, 2026))
ANIOS_BR = list(range(2017, 2026))


def escala_oecd_mod(n14: pd.Series, n_menores: pd.Series) -> pd.Series:
    """Tamaño equivalente OCDE modificada."""
    con_adulto = n14 > 0
    return np.where(con_adulto, 1 + 0.5 * (n14 - 1) + 0.3 * n_menores,
                    1 + 0.3 * (n_menores - 1))


def wquantile(x: np.ndarray, w: np.ndarray, p: float) -> float:
    """Percentil ponderado como en Eurostat: si el acumulado cae justo en p, promedia."""
    o = np.argsort(x, kind="mergesort")
    x, w = np.asarray(x)[o], np.asarray(w)[o]
    cw = np.cumsum(w)
    t = p * cw[-1]
    i = np.searchsorted(cw, t)
    if np.isclose(cw[i], t) and i + 1 < len(x):
        return (x[i] + x[i + 1]) / 2
    return x[i]


def gini(x: np.ndarray, w: np.ndarray) -> float:
    o = np.argsort(x, kind="mergesort")
    x, w = np.asarray(x, float)[o], np.asarray(w, float)[o]
    cw = np.cumsum(w)
    return 100 * ((2 * np.sum(w * x * cw) - np.sum(w ** 2 * x)) / (cw[-1] * np.sum(w * x)) - 1)


def s80s20(x: np.ndarray, w: np.ndarray) -> float:
    p20, p80 = wquantile(x, w, 0.2), wquantile(x, w, 0.8)
    return np.sum((w * x)[x > p80]) / np.sum((w * x)[x <= p20])


def pct(mask, w) -> float:
    return 100 * np.sum(w[mask]) / np.sum(w)


def indicadores(p: pd.DataFrame, umbral_ancla: float | None = None,
                ref: pd.DataFrame | None = None) -> dict[str, float]:
    """P: personas con columnas eq, eq_pre_sin_pens, eq_pre_total, w, edad, sexo (1 varón, 2 mujer)."""
    ref = p if ref is None else ref
    x, w = p.yeq.to_numpy(float), p.w.to_numpy(float)
    med = wquantile(ref.yeq.to_numpy(float), ref.w.to_numpy(float), 0.5)
    media = np.average(ref.yeq, weights=ref.w)
    u = {f"umbral_md{k}": med * k / 100 for k in (40, 50, 60, 70)}
    u |= {f"umbral_mn{k}": media * k / 100 for k in (40, 50, 60)}
    out: dict[str, float] = {"mediana_eq": med, "media_eq": media, **u}
    for k, v in u.items():
        out["arop_" + k.split("_")[1]] = pct(x < v, w)
    z = u["umbral_md60"]
    pobre = x < z
    out["brecha_relativa"] = 100 * (z - wquantile(x[pobre], w[pobre], 0.5)) / z if pobre.any() else np.nan
    for nombre, sel in [("0_17", p.edad < 18), ("18_64", p.edad.between(18, 64)), ("65_mas", p.edad >= 65),
                        ("varones", p.sexo == 1), ("mujeres", p.sexo == 2)]:
        s = sel.to_numpy()
        out[f"arop_md60_{nombre}"] = pct(pobre[s], w[s])
    out["arop_antes_transf_sin_pensiones"] = pct(p.eq_pre_sin_pens.to_numpy(float) < z, w)
    out["arop_antes_transf_con_pensiones"] = pct(p.eq_pre_total.to_numpy(float) < z, w)
    if umbral_ancla is not None:
        out["umbral_anclado"] = umbral_ancla
        out[f"arop_anclada_{ANIO_ANCLA}"] = pct(x < umbral_ancla, w)
    out["gini"] = gini(x, w)
    out["s80s20"] = s80s20(x, w)
    out["umbral_md60_hogar_2a2m"] = z * 2.1
    return out


RE_PENS = re.compile(r"^V2(_\d+)?_M$|^V21(_\d+)?_M$|^V22(_\d+)?_M$")
RE_SOC = re.compile(r"^V4_M$|^V5(_\d+)?_M$|^V11(_\d+)?_M$")


def eph_personas(anio: int, trim: int) -> pd.DataFrame:
    with zipfile.ZipFile(pb._zip_path(anio, trim)) as z:
        name = [n for n in z.namelist() if re.search(r"(individual|personas)[^/]*\.txt$", n, re.I)][0]
        raw = z.read(name)
    base = {"CODUSU", "NRO_HOGAR", "COMPONENTE", "REGION", "CH04", "CH06", "ITF", "PONDIH"}
    df = pd.read_csv(io.BytesIO(raw), sep=";", low_memory=False, encoding="latin-1",
                     usecols=lambda c: c.strip().upper() in base or RE_PENS.match(c.strip().upper())
                     or RE_SOC.match(c.strip().upper()))
    df.columns = [c.strip().upper() for c in df.columns]
    for c in df.columns:
        if c not in ("CODUSU",) and df[c].dtype == object:
            df[c] = pd.to_numeric(df[c].str.replace(",", ".", regex=False), errors="coerce")
    pens = [c for c in df.columns if RE_PENS.match(c)]
    soc = [c for c in df.columns if RE_SOC.match(c)]
    df["pens"] = df[pens].clip(lower=0).fillna(0).sum(axis=1)
    df["soc"] = df[soc].clip(lower=0).fillna(0).sum(axis=1)
    return df[(df.NRO_HOGAR < 51) & (df.COMPONENTE < 51)]


def personas_desde_hogar(d: pd.DataFrame, hid: str, ingreso: str, pens: str, soc: str,
                         edad: str, sexo: str, w: str, extra: list[str]) -> pd.DataFrame:
    """Arma el archivo de personas con ingreso equivalente (antes y después de transferencias)."""
    d = d.assign(_a14=d[edad] >= 14)
    g = d.groupby(hid).agg(n14=("_a14", "sum"), n=("_a14", "size"), Y=(ingreso, "first"),
                           P=(pens, "sum"), S=(soc, "sum"))
    g["escala"] = escala_oecd_mod(g.n14, g.n - g.n14)
    g["yeq"] = g.Y / g.escala
    g["eq_pre_sin_pens"] = (g.Y - g.S).clip(lower=0) / g.escala
    g["eq_pre_total"] = (g.Y - g.S - g.P).clip(lower=0) / g.escala
    p = d[[hid, edad, sexo, w, *extra]].rename(columns={edad: "edad", sexo: "sexo", w: "w"})
    return p.merge(g[["escala", "yeq", "eq_pre_sin_pens", "eq_pre_total"]], left_on=hid, right_index=True)


def argentina_anio(anio: int, ipc: pd.Series, trims=(1, 2, 3, 4)) -> pd.DataFrame:
    base = ipc[pd.period_range(f"{anio}-{3*min(trims)-2:02d}", f"{anio}-{3*max(trims):02d}", freq="M")].mean()
    partes = []
    for t in trims:
        d = eph_personas(anio, t)
        f = base / ipc[pd.period_range(f"{anio}-{3*t-2:02d}", periods=3, freq="M")].mean()
        for c in ("ITF", "pens", "soc"):
            d[c] = d[c] * f
        d["hid"] = d.CODUSU.astype(str) + "_" + d.NRO_HOGAR.astype(str) + f"_{t}"
        d["edad"] = d.CH06.clip(lower=0)
        partes.append(personas_desde_hogar(d, "hid", "ITF", "pens", "soc", "edad", "CH04", "PONDIH", ["REGION"]))
    p = pd.concat(partes, ignore_index=True)
    return p[p.w > 0]


INSS_PROG = {
    2020: [1045.00, 2089.60, 3134.40, 6101.06], 2021: [1100.00, 2203.48, 3305.22, 6433.57],
    2022: [1212.00, 2427.35, 3641.03, 7087.22], 2023: [1320.00, 2571.29, 3856.94, 7507.49],
    2024: [1412.00, 2666.68, 4000.03, 7786.02], 2025: [1518.00, 2793.88, 4190.83, 8157.41]}
INSS_PLANA = {
    2017: [1659.38, 2765.66, 5531.31], 2018: [1693.72, 2822.90, 5645.80], 2019: [1751.81, 2919.72, 5839.45]}
_IR_2015 = (1903.98, [142.80, 354.80, 636.13, 869.36], 0.0)
_IR_2023 = (2112.00, [158.40, 370.40, 651.73, 884.96], 528.00)
_IR_2024 = (2259.20, [169.44, 381.44, 662.77, 896.00], 564.80)
_IR_2025 = (2428.80, [182.16, 394.16, 675.49, 908.73], 607.20)
IRRF = {2017: [(12, _IR_2015)], 2018: [(12, _IR_2015)], 2019: [(12, _IR_2015)], 2020: [(12, _IR_2015)],
        2021: [(12, _IR_2015)], 2022: [(12, _IR_2015)], 2023: [(4, _IR_2015), (8, _IR_2023)],
        2024: [(1, _IR_2023), (11, _IR_2024)], 2025: [(4, _IR_2024), (8, _IR_2025)]}
IR_TRAMOS = [2826.65, 3751.05, 4664.68]


def inss(anio: int, bruto: np.ndarray) -> np.ndarray:
    if anio in INSS_PLANA:
        t = INSS_PLANA[anio]
        tasa = np.select([bruto <= t[0], bruto <= t[1]], [0.08, 0.09], 0.11)
        return tasa * np.minimum(bruto, t[2])
    t = INSS_PROG[anio]
    piso = np.r_[0, t[:-1]]
    tasas = np.array([0.075, 0.09, 0.12, 0.14])
    return sum(r * np.clip(np.minimum(bruto, hi) - lo, 0, None) for r, lo, hi in zip(tasas, piso, t))


def irrf_tabla(base: np.ndarray, tabla) -> np.ndarray:
    exento, ded, _ = tabla
    lim = [exento, *IR_TRAMOS]
    tasa = np.select([base <= lim[0], base <= lim[1], base <= lim[2], base <= lim[3]], [0, .075, .15, .225], .275)
    dd = np.select([base <= lim[0], base <= lim[1], base <= lim[2], base <= lim[3]], [0, *ded[:3]], ded[3])
    return np.clip(base * tasa - dd, 0, None)


def irrf(anio: int, renta: np.ndarray, deduccion_legal: np.ndarray, extra_exento: np.ndarray | float = 0.0) -> np.ndarray:
    """Promedio mensual del año según los meses de vigencia de cada tabla."""
    tot = 0.0
    for meses, tabla in IRRF[anio]:
        desc = np.maximum(deduccion_legal, tabla[2])
        tot = tot + meses * irrf_tabla(np.clip(renta - desc - extra_exento * (tabla[0] / _IR_2015[0]), 0, None), tabla)
    return tot / 12


@lru_cache(maxsize=None)
def brasil_anio(anio: int, neto: bool = True) -> pd.DataFrame:
    d = pnadc.leer(anio).merge(pnadc.deflactor(anio), on=["Trimestre", "UF"], how="left")
    d = d[~d.V2005.isin([17, 18, 19])].copy()
    trab = d.VD4016.fillna(0).to_numpy(float)
    formal = d.VD4009.isin([1, 3, 5, 7]).to_numpy()
    c_inss = np.where(formal, inss(anio, trab), 0.0)
    ir_trab = np.where(formal, irrf(anio, trab, c_inss), 0.0)
    pen = d.V5004A2.fillna(0).to_numpy(float)
    ir_pen = np.where(pen > 0, irrf(anio, pen, np.zeros_like(pen),
                                    np.where(d.V2009 >= 65, _IR_2015[0], 0.0)), 0.0)
    d["impuestos"] = (c_inss + ir_trab + ir_pen) if neto else 0.0
    d["pens"] = pen
    d["soc"] = d[["V5001A2", "V5002A2", "V5003A2", "V5005A2"]].fillna(0).sum(axis=1)
    imp_hogar = d.groupby("dom_id").impuestos.transform("sum")
    d["Y"] = (d.VD5007 - imp_hogar).clip(lower=0)
    for c in ("Y", "pens", "soc"):
        d[c] = d[c] * d.CO1e
    d = d[d.VD5007.notna()]
    d["rdpc_real"] = d.VD5008 * d.CO1e
    p = personas_desde_hogar(d, "dom_id", "Y", "pens", "soc", "V2009", "V2007", "V1032",
                             ["V1022", "regiao", "rdpc_real"])
    return p


def control_relativa_ibge(anio: int) -> float:
    """Línea relativa de IBGE: 50% de la mediana del ingreso per cápita (Tabela 2.17)."""
    p = brasil_anio(anio, neto=False)
    x, w = p.rdpc_real.to_numpy(float), p.w.to_numpy(float)
    return pct(x < 0.5 * wquantile(x, w, 0.5), w)


def comparativa(ar: pd.DataFrame, br: pd.DataFrame) -> pd.DataFrame:
    """Mismo año, tres métodos: INDEC (canasta absoluta), IBGE (US$ 8,30 PPA 2021), Eurostat (60% mediana)."""
    ar_indec = pd.read_csv(REP / "indec_vs_metodo_brasil.csv").groupby("anio")[["INDEC_pobreza"]].mean()
    ar_ibge = (pd.read_csv(PROC / "argentina_metodo_brasil.csv").query("deflactor == 'trimestre'")
               .set_index("anio").us830)
    br_ibge = mb.brasil_oficial().set_index(["anio", "grupo"]).us830
    br_indec = pd.read_csv(REP / "brasil_metodo_indec.csv").set_index(["anio", "grupo"]).INDEC_pobreza_personas
    eu = pd.concat([ar, br]).set_index(["anio", "grupo"])
    ppa = {"Argentina": mb.ppa_2021("AR"), "Brasil": mb.PPA_BR_IBGE}
    cpi = {"Argentina": mb.ipc_ar(), "Brasil": mb.ipca_br()}
    filas = []
    for a in sorted(set(ANIOS_AR) & set(ANIOS_BR)):
        for pais, g, g_ibge, g_eu in [("Argentina", "Argentina urbana", None, "Argentina urbana"),
                                      ("Brasil", "Brasil total", "Total", "Brasil total"),
                                      ("Brasil", "Brasil urbano", "Urbana", "Brasil urbano"),
                                      ("Brasil", "Brasil urbano (umbral urbano)", "Urbana", "Brasil urbano (umbral urbano)")]:
            e = eu.loc[(a, g_eu)]
            f = mb.media_anual(cpi[pais], a) / mb.media_anual(cpi[pais], 2021)
            fila = {"anio": a, "poblacion": g,
                    "INDEC_canasta": ar_indec.INDEC_pobreza.get(a) if pais == "Argentina"
                    else br_indec.get((a, g.split(" (")[0])),
                    "IBGE_us830": ar_ibge.get(a) if pais == "Argentina" else br_ibge.get((a, g_ibge)),
                    "Eurostat_AROP60": e.arop_md60, "Eurostat_AROP50": e.arop_md50,
                    f"Eurostat_anclada_{ANIO_ANCLA}": e[f"arop_anclada_{ANIO_ANCLA}"],
                    "umbral60_usd_ppa_dia": e.umbral_md60 / (ppa[pais] * f) / mb.DIAS_MES,
                    "gini_equivalente": e.gini}
            filas.append(fila)
    return pd.DataFrame(filas)


def serie(nombre: str, anios, cargar, ipc: pd.Series, grupos) -> pd.DataFrame:
    """Grupos: lista de (etiqueta, función que filtra p) medidos con el umbral nacional."""
    filas, ancla = [], None
    datos = {a: cargar(a) for a in anios}
    p0 = datos[ANIO_ANCLA]
    z0 = 0.6 * wquantile(p0.yeq.to_numpy(float), p0.w.to_numpy(float), 0.5)
    for a, p in datos.items():
        ancla = z0 * mb.media_anual(ipc, a) / mb.media_anual(ipc, ANIO_ANCLA)
        for g, f in grupos:
            sub = f(p)
            filas.append({"pais": nombre, "anio": a, "grupo": g, **indicadores(sub, ancla, ref=p)})
    return pd.DataFrame(filas)


def main():
    REP.mkdir(exist_ok=True)

    ipc, ipca = mb.ipc_ar(), mb.ipca_br()

    print("\n2) Argentina (EPH, 31 aglomerados urbanos)")
    ar = serie("Argentina", ANIOS_AR, lambda a: argentina_anio(a, ipc), ipc,
               [("Argentina urbana", lambda p: p)] +
               [(f"Argentina {n}", (lambda r: lambda p: p[p.REGION == r])(r)) for r, n in pb.REGIONES.items()])
    p26 = argentina_anio(2026, ipc, trims=(1, 2))
    z0 = ar[(ar.anio == ANIO_ANCLA) & (ar.grupo == "Argentina urbana")].umbral_md60.iloc[0]
    anc = z0 * ipc[pd.period_range("2026-01", "2026-06", freq="M")].mean() / mb.media_anual(ipc, ANIO_ANCLA)
    ar = pd.concat([ar, pd.DataFrame([{"pais": "Argentina", "anio": 2026, "grupo": "Argentina urbana (1S2026)",
                                       **indicadores(p26, anc)}])], ignore_index=True)
    ar.to_csv(REP / "europeo_argentina.csv", index=False)

    print("\n3) Brasil (PNAD Contínua, ingreso neto simulado)")
    REGS = ["Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"]
    grupos_br = ([("Brasil total", lambda p: p), ("Brasil urbano", lambda p: p[p.V1022 == 1])] +
                 [(f"Brasil {r}", (lambda r: lambda p: p[p.regiao == r])(r)) for r in REGS])
    br = serie("Brasil", ANIOS_BR, brasil_anio, ipca, grupos_br)
    urb = serie("Brasil", ANIOS_BR, lambda a: brasil_anio(a).query("V1022 == 1"), ipca,
                [("Brasil urbano (umbral urbano)", lambda p: p)])
    bruto = serie("Brasil", ANIOS_BR, lambda a: brasil_anio(a, neto=False), ipca,
                  [("Brasil total (ingreso bruto)", lambda p: p)])
    br = pd.concat([br, urb, bruto], ignore_index=True)
    br.to_csv(REP / "europeo_brasil.csv", index=False)

    print("\n4) Control: línea relativa de IBGE (50% de la mediana per cápita)")
    of = mb.brasil_oficial().query("grupo == 'Total'").set_index("anio").mediana_50
    ctrl = pd.DataFrame([{"anio": a, "replica": control_relativa_ibge(a), "oficial_ibge": of.get(a)}
                         for a in ANIOS_BR])
    ctrl.to_csv(REP / "validacion_mediana_ibge.csv", index=False)
    print(ctrl.round(2).to_string(index=False))

    cols = ["anio", "grupo", "umbral_md60", "arop_md60", "arop_md50", "arop_md40", "arop_md70",
            "brecha_relativa", "arop_md60_0_17", "arop_md60_65_mas", "arop_antes_transf_sin_pensiones",
            "arop_antes_transf_con_pensiones", f"arop_anclada_{ANIO_ANCLA}", "gini", "s80s20"]
    for df, g in [(ar, "Argentina urbana"), (br, "Brasil total"), (br, "Brasil urbano (umbral urbano)"),
                  (br, "Brasil total (ingreso bruto)")]:
        print(f"\n{g}")
        print(df[df.grupo == g][cols[:1] + cols[2:]].round(1).to_string(index=False))

    print("\n5) Tres métodos, misma población (% de personas)")
    c = comparativa(ar, br)
    c.to_csv(REP / "comparativa_metodos_ar_br.csv", index=False)
    print(c.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
