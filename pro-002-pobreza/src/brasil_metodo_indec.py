"""Brasil medido con el método INDEC (PNAD Contínua anual, 1ª visita)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pnadc
import pobreza as pb
import metodo_brasil as mb

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "data" / "raw" / "externos"
REP = ROOT / "reports"
ANIOS = list(range(2017, 2026))


def icp_ppp(pais: str, serie: str) -> float:
    d = json.load(open(EXT / "icp_ppp_2021.json", encoding="utf-8"))["source"]["data"]
    for r in d:
        v = {x["concept"]: x["id"] for x in r["variable"]}
        if v["Country"] == pais and v["Classification"] == "PPPGlob" and v["Series"] == serie:
            return r["value"]
    raise KeyError((pais, serie))


def ipca_grupos() -> pd.DataFrame:
    d = pd.concat([pd.DataFrame(json.load(open(EXT / f, encoding="utf-8"))[1:])
                   for f in ("ipca_grupos_sidra_2017_2019.json", "ipca_grupos_sidra.json")])
    d["v"] = d.V.astype(float)
    p = d.pivot(index="D3C", columns="D4C", values="v").rename(columns={"7169": "general", "7170": "alimentos"})
    idx = (1 + p / 100).cumprod()
    idx.index = pd.PeriodIndex(idx.index, freq="M")
    return idx.groupby(idx.index.year).mean()


def canastas_brasil() -> pd.DataFrame:
    can = pd.read_csv(pb.CANASTAS)
    g = can[(can.region == 1) & (can.anio == 2021)]
    cba21, cbt21 = g.cba.mean(), g.cbt.mean()
    r_food = icp_ppp("BRA", "1101000") / icp_ppp("ARG", "1101000")
    r_cons = mb.PPA_BR_IBGE / mb.ppa_2021("AR")
    cba_br21 = cba21 * r_food
    cbt_br21 = cba_br21 + (cbt21 - cba21) * r_cons
    ip = ipca_grupos()
    filas = []
    for a in ANIOS:
        cba = cba_br21 * ip.loc[a, "alimentos"] / ip.loc[2021, "alimentos"]
        cbt = cbt_br21 * ip.loc[a, "general"] / ip.loc[2021, "general"]
        filas.append({"anio": a, "cba_ae": cba, "cbt_ae": cbt, "ice": cbt / cba,
                      "cba_ar_gba_2021": cba21, "cbt_ar_gba_2021": cbt21,
                      "ppa_alimentos_brl_por_ars": r_food, "ppa_consumo_brl_por_ars": r_cons})
    return pd.DataFrame(filas)


def hogares(anio: int) -> pd.DataFrame:
    d = pnadc.leer(anio).merge(pnadc.deflactor(anio), on=["Trimestre", "UF"], how="left")
    d = d[~d.V2005.isin([17, 18, 19])].copy()
    d["AE"] = pb.adulto_equivalente(d.V2007, d.V2009)
    d["jefe_peso"] = np.where(d.V2005 == 1, d.V1032, 0.0)
    d["edad"] = d.V2009
    for g, sel in [("n_0_14", d.edad <= 14), ("n_15_29", d.edad.between(15, 29)),
                   ("n_30_64", d.edad.between(30, 64)), ("n_65", d.edad >= 65)]:
        d[g] = sel * d.V1032
    d["wp"] = d.V1032
    h = d.groupby("dom_id").agg(AE=("AE", "sum"), miembros=("AE", "size"), wp=("wp", "sum"),
                                peso_hogar=("jefe_peso", "sum"), ingreso=("VD5007", "first"),
                                rdpc=("VD5008", "first"), CO1e=("CO1e", "first"),
                                urbano=("V1022", "first"), regiao=("regiao", "first"),
                                n_0_14=("n_0_14", "sum"), n_15_29=("n_15_29", "sum"),
                                n_30_64=("n_30_64", "sum"), n_65=("n_65", "sum")).reset_index()
    h["ingreso_real"] = h.ingreso * h.CO1e
    h["rdpc_real"] = h.rdpc * h.CO1e
    return h[h.ingreso.notna()]


def tasas(h: pd.DataFrame, cba: float, cbt: float, lineas_bm: dict[str, float]) -> dict[str, float]:
    pobre = h.ingreso_real < h.AE * cbt
    indig = h.ingreso_real < h.AE * cba
    out = {"INDEC_pobreza_personas": 100 * np.average(pobre, weights=h.wp),
           "INDEC_pobreza_hogares": 100 * np.average(pobre, weights=h.peso_hogar),
           "INDEC_indigencia_personas": 100 * np.average(indig, weights=h.wp),
           "INDEC_indigencia_hogares": 100 * np.average(indig, weights=h.peso_hogar)}
    for k, v in lineas_bm.items():
        out[f"IBGE_{k}_personas"] = 100 * np.average(h.rdpc_real < v, weights=h.wp)
    for col, nombre in [("n_0_14", "0_14"), ("n_65", "65_mas")]:
        out[f"INDEC_pobreza_{nombre}"] = 100 * (h[col] * pobre).sum() / h[col].sum()
    return out


def main():
    REP.mkdir(exist_ok=True)
    can = canastas_brasil()
    print(can.round(3).to_string(index=False))
    ipca = mb.ipca_br()
    filas = []
    for _, c in can.iterrows():
        a = int(c.anio)
        lin = mb.lineas(a, mb.PPA_BR_IBGE, ipca)
        h = hogares(a)
        for nombre, sub in [("Brasil total", h), ("Brasil urbano", h[h.urbano == 1])] + \
                [(f"Brasil {r}", h[h.regiao == r]) for r in ["Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"]]:
            filas.append({"anio": a, "grupo": nombre, **tasas(sub, c.cba_ae, c.cbt_ae, lin)})
    res = pd.DataFrame(filas)
    res.to_csv(REP / "brasil_metodo_indec.csv", index=False)

    of = mb.brasil_oficial().set_index(["anio", "grupo"])
    print("\nControl: método IBGE sobre los microdatos vs cifra oficial (US$ 8,30 / US$ 3,00)")
    for a in ANIOS:
        for g, go in [("Brasil total", "Total"), ("Brasil urbano", "Urbana")]:
            r = res[(res.anio == a) & (res.grupo == g)].iloc[0]
            o = of.loc[(a, go)]
            print(f"  {a} {g}: {r.IBGE_us830_personas:.1f} (oficial {o.us830:.1f}) | "
                  f"{r.IBGE_us300_personas:.1f} (oficial {o.us300:.1f})")

    ar = pd.read_csv(REP / "indec_vs_metodo_brasil.csv")
    ar_anual = ar.groupby("anio")[["INDEC_pobreza", "Brasil_pobreza_us830", "INDEC_indigencia",
                                   "Brasil_extrema_us300"]].mean()
    tab = []
    for a in ANIOS:
        b = res[(res.anio == a) & (res.grupo == "Brasil urbano")].iloc[0]
        bt = res[(res.anio == a) & (res.grupo == "Brasil total")].iloc[0]
        x = ar_anual.loc[a]
        tab += [
            {"anio": a, "pais": "Argentina (urbana)", "pobreza_INDEC": x.INDEC_pobreza,
             "pobreza_IBGE_us830": x.Brasil_pobreza_us830, "indigencia_INDEC": x.INDEC_indigencia,
             "extrema_IBGE_us300": x.Brasil_extrema_us300},
            {"anio": a, "pais": "Brasil (urbano)", "pobreza_INDEC": b.INDEC_pobreza_personas,
             "pobreza_IBGE_us830": b.IBGE_us830_personas, "indigencia_INDEC": b.INDEC_indigencia_personas,
             "extrema_IBGE_us300": b.IBGE_us300_personas},
            {"anio": a, "pais": "Brasil (total)", "pobreza_INDEC": bt.INDEC_pobreza_personas,
             "pobreza_IBGE_us830": bt.IBGE_us830_personas, "indigencia_INDEC": bt.INDEC_indigencia_personas,
             "extrema_IBGE_us300": bt.IBGE_us300_personas}]
    tab = pd.DataFrame(tab).round(1)
    tab.to_csv(REP / "cruce_metodos_ar_br.csv", index=False)
    print("\nCruce de métodos (% de personas)")
    print(tab.to_string(index=False))
    print("\nBrasil por región, método INDEC (2025)")
    print(res[res.anio == 2025][["grupo", "INDEC_pobreza_personas", "INDEC_indigencia_personas",
                                 "IBGE_us830_personas", "INDEC_pobreza_0_14", "INDEC_pobreza_65_mas"]]
          .round(1).to_string(index=False))


if __name__ == "__main__":
    main()
