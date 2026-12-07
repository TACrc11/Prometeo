"""Exporta los números de la página web del estudio (reports/web_data.json)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodo_brasil as mb
import metodo_europeo as me

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports"
ANIO = 2025


def r1(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 1)


def ppa_dia(monto_mes: float, pais: str, anio: int) -> float:
    """Pesos o reales por mes -> dólares PPA 2021 por día."""
    cpi, ppa = (mb.ipc_ar(), mb.ppa_2021("AR")) if pais == "AR" else (mb.ipca_br(), mb.PPA_BR_IBGE)
    f = mb.media_anual(cpi, anio) / mb.media_anual(cpi, 2021)
    return monto_mes / (ppa * f) / mb.DIAS_MES


def desfile() -> dict:
    """Ingreso per cápita por percentil (US$ PPA 2021 por día), 2025: el desfile de Pen."""
    ipc = mb.ipc_ar()
    ar = mb.anio_eph(ANIO, ipc)
    ar = ar[ar.PONDIH > 0]
    br = me.brasil_anio(ANIO, neto=False)
    out = {}
    for k, x, w in [("AR", ar.rdpc_real, ar.PONDIH), ("BR", br.rdpc_real, br.w)]:
        x, w = x.to_numpy(float), w.to_numpy(float)
        q = [me.wquantile(x, w, p / 100) for p in range(1, 100)]
        out[k] = [round(ppa_dia(v, k, ANIO), 2) for v in q]
    return out


def desfile_local() -> dict:
    """Ingreso per cápita por percentil en moneda local por mes, a precios promedio de 2025."""
    ipc = mb.ipc_ar()
    ar = mb.anio_eph(ANIO, ipc)
    ar = ar[ar.PONDIH > 0]
    br = me.brasil_anio(ANIO, neto=False)
    out = {}
    for k, x, w in [("AR", ar.rdpc_real, ar.PONDIH), ("BR", br.rdpc_real, br.w)]:
        x, w = x.to_numpy(float), w.to_numpy(float)
        out[k] = [round(me.wquantile(x, w, p / 100), 2) for p in range(1, 100)]
    out["poblacion"] = {"AR": round(float(ar.PONDIH.sum()) / ar.trimestre.nunique()), "BR": round(float(br.w.sum()))}
    return out


def moneda() -> dict:
    """Factores para pasar montos de 2025 (moneda local) a pesos, dólares o reales de noviembre 2026."""
    ext = ROOT / "data" / "raw" / "externos"
    bcra = json.load(open(ext / "bcra_usd_2026_11.json", encoding="utf-8"))["results"]
    ars = float(np.mean([r["detalle"][0]["tipoCotizacion"] for r in bcra]))
    ptax = json.load(open(ext / "ptax_usd_2026_11.json", encoding="utf-8"))["value"]
    brl = float(np.mean([r["cotacaoVenda"] for r in ptax]))
    ipc, ipca = mb.ipc_ar(), mb.ipca_br()
    mes = min(ipc.index.max(), ipca.index.max())
    return {"ar_ipc": round(float(ipc[mes] / mb.media_anual(ipc, ANIO)), 5),
            "br_ipc": round(float(ipca[mes] / mb.media_anual(ipca, ANIO)), 5),
            "ipc_mes": str(mes), "cambio_mes": "2026-11",
            "ars_usd": round(ars, 2), "brl_usd": round(brl, 4)}


def main():
    c = pd.read_csv(REP / "comparativa_metodos_ar_br.csv")
    ar = pd.read_csv(REP / "europeo_argentina.csv")
    br = pd.read_csv(REP / "europeo_brasil.csv")
    val = pd.read_csv(REP / "validacion_serie.csv").query("canasta == 'trimestre'")
    bi = pd.read_csv(REP / "brasil_metodo_indec.csv")

    serie = []
    for _, f in c.iterrows():
        serie.append({"anio": int(f.anio), "pob": f.poblacion, "indec": r1(f.INDEC_canasta),
                      "ibge": r1(f.IBGE_us830), "eu": r1(f.Eurostat_AROP60),
                      "ancla": r1(f[f"Eurostat_anclada_{me.ANIO_ANCLA}"]), "umbral_eu": r1(f.umbral60_usd_ppa_dia),
                      "gini": r1(f.gini_equivalente)})

    def eu(df, g):
        x = df[(df.grupo == g) & (df.anio == ANIO)].iloc[0]
        return {k: r1(x[k]) for k in ["arop_md60", "arop_md50", "arop_md40", "arop_md70", "brecha_relativa",
                                       "arop_md60_0_17", "arop_md60_18_64", "arop_md60_65_mas",
                                       "arop_antes_transf_sin_pensiones", "arop_antes_transf_con_pensiones",
                                       "gini", "s80s20"]}

    can = pd.read_csv(ROOT / "data" / "processed" / "canastas_regionales.csv")
    cbt_gba = can[(can.region == 1) & (can.anio == ANIO)].cbt.mean()
    import brasil_metodo_indec as bmi
    can_br = bmi.canastas_brasil().set_index("anio").loc[ANIO]
    lin_ar = mb.lineas(ANIO, mb.ppa_2021("AR"), mb.ipc_ar())["us830"]
    lin_br = mb.lineas(ANIO, mb.PPA_BR_IBGE, mb.ipca_br())["us830"]
    eu_ar = ar[(ar.grupo == "Argentina urbana") & (ar.anio == ANIO)].umbral_md60.iloc[0]
    eu_br = br[(br.grupo == "Brasil total") & (br.anio == ANIO)].umbral_md60.iloc[0]
    persona = {"AR": {"indec": round(cbt_gba), "ibge": round(lin_ar), "eu": round(eu_ar)},
               "BR": {"indec": round(can_br.cbt_ae), "ibge": round(lin_br), "eu": round(eu_br)}}
    datos = {
        "persona": persona,
        "anio": ANIO,
        "serie": serie,
        "eu": {"AR": eu(ar, "Argentina urbana"), "BR": eu(br, "Brasil total"),
               "BRu": eu(br, "Brasil urbano (umbral urbano)")},
        "lineas": {"indec_ar": r1(ppa_dia(cbt_gba, "AR", ANIO)), "ibge": 8.3,
                   "eu_ar": r1(c[(c.anio == ANIO) & (c.poblacion == "Argentina urbana")].umbral60_usd_ppa_dia.iloc[0]),
                   "eu_br": r1(c[(c.anio == ANIO) & (c.poblacion == "Brasil total")].umbral60_usd_ppa_dia.iloc[0])},
        "regiones_br_indec": {g.replace("Brasil ", ""): r1(v) for g, v in
                              bi[(bi.anio == ANIO) & bi.grupo.str.match(r"Brasil (Norte|Nordeste|Sudeste|Sul|Centro-Oeste)")]
                              .set_index("grupo").INDEC_pobreza_personas.items()},
        "validacion": [{"p": f"{int(f.semestre)}S{int(f.anio)}", "of": r1(f.oficial), "rep": r1(f.replica)}
                       for _, f in val[val.indicador == "pobreza_personas"].iterrows()],
        "val_error_medio": round(float(val[val.indicador.isin(["pobreza_personas", "indigencia_personas"])].dif_pp.abs().mean()), 2),
        "val_error_max": r1(val[val.indicador.isin(["pobreza_personas", "indigencia_personas"])].dif_pp.abs().max()),
        "desfile": desfile(),
        "desfile_local": desfile_local(),
        "moneda": moneda(),
    }
    (REP / "web_data.json").write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    print("escrito", REP / "web_data.json")


if __name__ == "__main__":
    main()
