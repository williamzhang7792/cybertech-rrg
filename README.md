# CyberTech RRG — Rate Engine and Financial Model

I built a regulatory filing package and go-to-market strategy for a Cyber Liability Risk Retention Group targeting US tech companies. The entire model is config-driven — every assumption lives in [`config.py`](config.py) with source citations. Change one number, re-run, all workbooks update.

The submission package (docx, xlsx, PDFs, precedent filings, GTM presentation) is on [Google Drive](https://drive.google.com/drive/folders/1LBnKUIlYI4yzs9H2_WyaHMFEobimgcH6?usp=drive_link). This repo is the source code that generated it.

---

## What I built

- Monte Carlo loss simulation (10,000 trials, Poisson frequency, lognormal severity)
- Rate tables with ILFs, size factors, and schedule rating across 3 risk tiers
- 5-year feasibility pro forma with 5 stress scenarios
- Corgi P&L projections, unit economics, and GTM financial model
- Underwriting guidelines, policy forms, and reasoning narrative — all in markdown, converted to docx/pdf

---

## Quick start

```bash
pip install -r requirements.txt
python3 main.py
```

All workbooks regenerate. For the full pipeline including narrative documents:

```bash
make all
```

---

## Project structure

```
config.py               Every assumption, cited
main.py                 Run this, everything rebuilds

models/
  loss_model.py         Monte Carlo simulation
  rate_engine.py        ILF computation and rate tables
  projections.py        Pro forma, GTM projections, stress scenarios

builders/
  base_rates.py         Builds 02_Base_Rates_v1.xlsx
  feasibility.py        Builds 04_Feasibility_Study_v1.xlsx
  financial_model.py    Builds CyberTech_RRG_Financial_Model.xlsx
  research_tracker.py   Builds Precedent_Filing_Tracker.xlsx

docs/                   Markdown source for narrative documents
scripts/                Tooling for markdown-to-docx/pdf conversion
plots/                  Loss distribution chart
```

---

## Loss distribution

![Loss Distribution](plots/loss_distribution.png)

10,000 Monte Carlo trials. The 95th and 99th percentile lines inform reinsurance attachment ($500K) and capital requirements ($1M).

---

## Sources

I cited 10 SERFF filings and 5 industry sources. The three primary precedents:

| ID | Source | What I adapted |
|---|---|---|
| SELC-132037951 | Selective Insurance | Rate methodology, expense load, ILFs, schedule rating |
| SERT-5SSLYN344 | PICA RRG | Rating manual structure, actuarial memo, 5-year exhibit |
| SPRO-G134550909 | Accelerant National | Policy form language, coverage definitions, exclusions |

Secondary SERFF filings: Vouch/State National (STNA-132007333) for tech classification, FCCI (FCCS-133154366) for rate table format, Philadelphia Indemnity (PHLX-131804819) for UW guidelines, TDC (DCTR-132392072) for actuarial memo format, Harco/IAT (PERR-132462902) and Hudson (HINC-132456816) as Corgi-provided precedents, and GHARRP (GHAR-133937924) for Georgia RRG regulatory intelligence.

Industry sources: IBM Cost of a Data Breach Report (2024), NetDiligence Cyber Claims Study (2024), Coveware Quarterly Ransomware Report (Q4 2023), CAS Forum Winter 2005 (Conway), NAIC Risk Retention Group Handbook.

Full tracker with all 23 sources is in the submission package.

---

## Known limitations

1. Some Excel outputs are Python-computed snapshots rather than live formulas. ILFs, dashboard KPIs, scenario stress tests, and sensitivity tables are baked in at generation time. Consistent with the model but won't dynamically update if you edit Assumptions directly in Excel. This is an openpyxl limitation.

2. The loss model uses uncapped severities without policy limits or reinsurance recoveries. Results are a conservative upper bound on tail risk.
