"""Descarga microdatos EPH, cuadros de pobreza y documentos metodológicos de INDEC."""
from __future__ import annotations

import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.indec.gob.ar"
UA = {"User-Agent": "Mozilla/5.0"}

EPH_DIR = "/ftp/cuadros/menusuperior/eph/"
SOC_DIR = "/ftp/cuadros/sociedad/"


def eph_zips() -> list[str]:
    files = ["EPH_usu_2doTrim_2016_txt.zip", "EPH_usu_3erTrim_2016_txt.zip",
             "EPH_usu_4toTrim_2016_txt.zip", "EPH_usu_1er_Trim_2017_txt.zip"]
    for y in range(2017, 2027):
        for q in range(1, 5):
            if (y, q) == (2017, 1) or (y == 2026 and q > 2):
                continue
            files.append(f"EPH_usu_{q}_Trim_{y}_txt.zip")
    return files


CUADROS = ["03_17", "09_17", "03_18", "09_18", "03_19", "09_19", "04_20", "09_20",
           "03_21", "09_21", "03_22", "09_22", "03_23", "09_23", "03_24", "09_24",
           "03_25", "09_25", "03_26", "09_26"]

DESCARGAS: list[tuple[str, Path]] = (
    [(EPH_DIR + f, ROOT / "data/raw/eph" / f) for f in eph_zips()]
    + [(SOC_DIR + f"cuadros_informe_pobreza_{c}.xls",
        ROOT / "data/raw/indec/cuadros_pobreza" / f"cuadros_informe_pobreza_{c}.xls") for c in CUADROS]
    + [(SOC_DIR + "coeficientes_variacion_pobreza_09_26.xlsx",
        ROOT / "data/raw/indec/cuadros_pobreza/coeficientes_variacion_pobreza_09_26.xlsx"),
       (SOC_DIR + "serie_cba_cbt.xls", ROOT / "data/raw/indec/serie_cba_cbt.xls")]
    + [(SOC_DIR + f, ROOT / "docs/metodologia" / f) for f in [
        "EPH_metodologia_22_pobreza.pdf", "preguntas_frecuentes_cba_cbt.pdf",
        "nota_EPH_ingresos_06_17.pdf", "anexo_informe_eph_23_08_16.pdf",
        "EPH_nota_metodologica_1_trim_2019.pdf", "metodologia_eph_continua.pdf"]]
    + [(EPH_DIR + "EPH_consideraciones_metodologicas_2t20.pdf",
        ROOT / "docs/metodologia/EPH_consideraciones_metodologicas_2t20.pdf")]
    + [("/uploads/informesdeprensa/" + f, ROOT / "docs/metodologia" / f) for f in [
        "eph_pobreza_09_2670733F4C4D.pdf", "canasta_11_26E40C7C2106.pdf"]]
    + [("/uploads/informesdeprensa/" + f, ROOT / "docs/metodologia/informes_previos" / f) for f in [
        "eph_pobreza_02_16.pdf", "eph_pobreza_01_17.pdf"]]
    + [(EPH_DIR + f, ROOT / "docs/eph" / f) for f in [
        "EPH_registro_1T2026.pdf", "EPH_registro_2T2026.pdf",
        "EPH_estructura_bases_31_aglomerados.pdf", "EPH_Conceptos.pdf",
        "EPH_errores_muestreo.pdf", "codigosprovincias_09.pdf"]]
)


IBGE_SIS = "https://ftp.ibge.gov.br/Indicadores_Sociais/Sintese_de_Indicadores_Sociais/"
EXTERNAS: list[tuple[str, Path]] = [
    ("https://biblioteca.ibge.gov.br/visualizacao/livros/liv102368.pdf", ROOT / "docs/brasil/liv102368.pdf"),
    (IBGE_SIS + "Sintese_de_Indicadores_Sociais_Notas_Tecnicas/2017_12_15_nota_tecnica_deflacionamento_SIS.pdf",
     ROOT / "docs/brasil/2017_12_15_nota_tecnica_deflacionamento_SIS.pdf"),
    (IBGE_SIS + "Sintese_de_Indicadores_Sociais_2026/Tabelas/indice_das_tabelas_sis2026.pdf",
     ROOT / "docs/brasil/indice_das_tabelas_sis2026.pdf"),
    (IBGE_SIS + "Sintese_de_Indicadores_Sociais_2026/Tabelas/xlsx/2_Distribuicao_Renda_xlsx.zip",
     ROOT / "data/raw/brasil/2_Distribuicao_Renda_xlsx.zip"),
    ("https://api.worldbank.org/v2/country/ARG;BRA/indicator/PA.NUS.PRVT.PP?format=json&date=2017:2024&per_page=100",
     ROOT / "data/raw/externos/wb_ppp_consumo_privado.json"),
    ("https://apis.datos.gob.ar/series/api/series/?ids=148.3_INIVELNAL_DICI_M_26&format=csv&limit=1000",
     ROOT / "data/raw/externos/ipc_indec_nacional.csv"),
    ("https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/201601-202610",
     ROOT / "data/raw/externos/ipca_sidra.json"),
] + [(f"https://api.worldbank.org/pip/v1/pip?country={c}&year=all&povline={l}&ppp_version=2021&format=csv",
      ROOT / f"data/raw/externos/pip_{c}_{l}.csv") for c in ("ARG", "BRA") for l in ("3", "8.3")]
PNADC = "https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados/Visita/"
EXTERNAS += [
    (PNADC + "Visita_1/Dados/PNADC_2025_visita1_20260923.zip", ROOT / "data/raw/brasil/pnadc/PNADC_2025_visita1_20260923.zip"),
    (PNADC + "Visita_1/Dados/PNADC_2024_visita1_20251119.zip", ROOT / "data/raw/brasil/pnadc/PNADC_2024_visita1_20251119.zip"),
    (PNADC + "Visita_1/Documentacao/input_PNADC_2025_visita1_20260923.txt", ROOT / "data/raw/brasil/pnadc/input_PNADC_2025_visita1_20260923.txt"),
    (PNADC + "Visita_1/Documentacao/input_PNADC_2024_visita1_20251119.txt", ROOT / "data/raw/brasil/pnadc/input_PNADC_2024_visita1_20251119.txt"),
    (PNADC + "Visita_1/Documentacao/dicionario_PNADC_microdados_2025_visita1_20260923.xls", ROOT / "data/raw/brasil/pnadc/dicionario_PNADC_microdados_2025_visita1_20260923.xls"),
    (PNADC + "Documentacao_Geral/deflator_PNADC_2025.xls", ROOT / "data/raw/brasil/pnadc/deflator_PNADC_2025.xls"),
    (PNADC + "Documentacao_Geral/deflator_PNADC_2024.xls", ROOT / "data/raw/brasil/pnadc/deflator_PNADC_2024.xls"),
    (PNADC + "Documentacao_Geral/deflacionamento_PNADC_anual_visita.txt", ROOT / "data/raw/brasil/pnadc/deflacionamento_PNADC_anual_visita.txt"),
    ("https://api.worldbank.org/v2/sources/90/country/ARG;BRA/series/1101000;1100000;9020000/time/YR2021?format=json&per_page=200",
     ROOT / "data/raw/externos/icp_ppp_2021.json"),
    ("https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63/p/202001-202512/c315/7169,7170",
     ROOT / "data/raw/externos/ipca_grupos_sidra.json"),
]
EXTERNAS += [("https://apisidra.ibge.gov.br/values/t/1419/n1/all/v/63/p/201701-201912/c315/7169,7170",
              ROOT / "data/raw/externos/ipca_grupos_sidra_2017_2019.json")]
MES_CAMBIO = "2026-11"
EXTERNAS += [
    ("https://api.bcra.gob.ar/estadisticascambiarias/v1.0/Cotizaciones/USD?fechadesde=2026-11-01&fechahasta=2026-11-30",
     ROOT / "data/raw/externos/bcra_usd_2026_11.json"),
    ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarPeriodo(dataInicial=@dataInicial,"
     "dataFinalCotacao=@dataFinalCotacao)?@dataInicial='11-01-2026'&@dataFinalCotacao='11-30-2026'&$format=json",
     ROOT / "data/raw/externos/ptax_usd_2026_11.json"),
]
PNADC_SERIE = {2017: (1, "20250822", "20220224"), 2018: (1, "20250822", "20220224"),
               2019: (1, "20250822", "20230811"), 2020: (5, "20250822", "20220224"),
               2021: (5, "20250822", None), 2022: (1, "20250822", "20231129"),
               2023: (1, "20250822", "20241220")}
for _a, (_v, _fd, _fi) in PNADC_SERIE.items():
    _inp = f"input_PNADC_{_a}_visita{_v}" + (f"_{_fi}" if _fi else "") + ".txt"
    EXTERNAS += [
        (PNADC + f"Visita_{_v}/Dados/PNADC_{_a}_visita{_v}_{_fd}.zip",
         ROOT / f"data/raw/brasil/pnadc/PNADC_{_a}_visita{_v}_{_fd}.zip"),
        (PNADC + f"Visita_{_v}/Documentacao/{_inp}", ROOT / "data/raw/brasil/pnadc" / _inp),
        (PNADC + f"Documentacao_Geral/deflator_PNADC_{_a}.xls", ROOT / f"data/raw/brasil/pnadc/deflator_PNADC_{_a}.xls"),
    ]
DESCARGAS = DESCARGAS + EXTERNAS


def bajar(url: str, dest: Path) -> str:
    if dest.exists() and dest.stat().st_size > 0:
        return "ya estaba"
    dest.parent.mkdir(parents=True, exist_ok=True)
    for intento in range(3):
        try:
            r = requests.get(url if url.startswith("http") else BASE + url, headers=UA, timeout=120)
            if r.ok and "text/html" not in r.headers.get("Content-Type", ""):
                dest.write_bytes(r.content)
                return f"{len(r.content)/1e6:.1f} MB"
            return f"FALLA ({r.status_code}, {r.headers.get('Content-Type')})"
        except requests.RequestException as e:
            err = e
            time.sleep(3 * (intento + 1))
    return f"FALLA ({err})"


def main():
    fallas = 0
    for url, dest in DESCARGAS:
        res = bajar(url, dest)
        fallas += res.startswith("FALLA")
        print(f"{dest.relative_to(ROOT)}: {res}")
    z = ROOT / "data/raw/brasil/2_Distribuicao_Renda_xlsx.zip"
    if z.exists() and not (ROOT / "data/raw/brasil/sis2026_renda").exists():
        import zipfile
        zipfile.ZipFile(z).extractall(ROOT / "data/raw/brasil/sis2026_renda")
    print(f"\n{len(DESCARGAS)} archivos, {fallas} fallas")


if __name__ == "__main__":
    main()
