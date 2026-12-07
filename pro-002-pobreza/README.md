# PRO-002 · Argentina, Brazil and poverty

Argentina and Brazil measure poverty with different rules, so their official figures cannot be compared directly. Argentina's statistics office (INDEC) prices a basket of goods and services, Brazil's (IBGE) uses the World Bank line of US$ 8.30 a day in purchasing power parity, and Eurostat counts as at risk of poverty whoever earns less than 60% of the national median. This study first reproduces the official figures from the microdata and then measures both countries with all three rules.

Interactive page, in Spanish and English: [`docs/pobreza/`](../docs/pobreza/)

## Main results

- INDEC's poverty rate is reproduced from the EPH microdata for every semester between 2016 and 2026 with an average error of about 0.1 percentage points.
- IBGE's relative line (50% of the median per capita income) is reproduced from the PNAD Contínua in every year between 2017 and 2025.
- With the same rule, poverty is higher in Brazil than in urban Argentina in almost every year. In 2025, INDEC's basket gives 29.9% in urban Argentina and 42.6% in Brazil, IBGE's line 16.3% and 24.8%, and the European rule 22.4% and 23.8%.
- The rule changes the level much more than the ranking. Depending on the rule, Brazil's poverty in 2025 goes from 24.8% to 42.6%.
- The European rule barely moved during the 2024 Argentine crisis, because the median fell with everyone's income. With the line fixed at its 2019 value and adjusted only for inflation, urban Argentina reaches 33.3% in 2024.

## Method

Each rule follows the methodology of the institution that uses it: INDEC's Methodology no. 22 for the basket, IBGE's Synthesis of Social Indicators and the World Bank 2021 parities for the US$ 8.30 line, and Eurostat's EU-SILC methodology for the European rule (modified OECD scale, 60% of the national median). To apply INDEC's basket in Brazil, the 2021 Greater Buenos Aires basket is converted to reais with the World Bank food and consumption parities and updated with Brazilian inflation. For the European rule in Brazil, social security contributions and income tax are deducted from gross wages.

The EPH covers only Argentine cities, so the study also compares against urban Brazil. Both surveys record one month of income instead of the previous year's, and neither allows building the material deprivation part of the European indicator, so the European figures are an approximation.

## Data

- INDEC: Encuesta Permanente de Hogares (EPH), 2016 to the first semester of 2026, regional baskets and the poverty reports' tables.
- IBGE: annual PNAD Contínua 2017–2025 (1st visit, 5th in 2020 and 2021), deflators and the Synthesis of Social Indicators 2026.
- World Bank 2021 purchasing power parities, INDEC's CPI and IBGE's IPCA.
- BCRA official exchange rate and Banco Central do Brasil PTAX, November 2026, used only to show amounts on the web page.

`reports/` holds every result table and `data/processed/` the small intermediate files. The raw microdata are not in the repository because of their size.

## Reproduce

Python 3.11 or later.

```
pip install -r requirements.txt
python run_all.py --descargar
```

The first run downloads the microdata and official tables from INDEC, IBGE, the World Bank and both central banks (several GB), then rebuilds the baskets, the replication, the three rules for both countries and `reports/web_data.json`, which feeds the web page.

| Script | What it does |
|---|---|
| `src/descargar.py` | Downloads every source file and skips the ones already present |
| `src/canastas.py` | Regional baskets per semester from INDEC's tables |
| `src/pobreza.py` | INDEC poverty and indigence from the EPH |
| `src/validar.py` | Compares the replication with the official series |
| `src/metodo_brasil.py` | Argentina measured with IBGE's lines |
| `src/pnadc.py` | Reads the PNAD Contínua microdata |
| `src/brasil_metodo_indec.py` | Brazil measured with INDEC's basket |
| `src/metodo_europeo.py` | The European rule in both countries |
| `src/web_data.py` | Numbers for the interactive page |
