# CYBERTECH RRG: COVER NOTE

**Prepared by:** William Zhang | April 2026

## Purpose

Draft regulatory filing and go-to-market strategy for CyberTech RRG, a proposed Risk Retention Group writing Cyber Liability insurance for US technology companies. Domiciled in Georgia, managed by Corgi.

## Source Code

GitHub repo: github.com/williamzhang7792/cybertech-rrg. Contains the Monte Carlo loss model, rate engine, financial projections, and all workbook generators. Every assumption lives in config.py with source citations. See Glossary for definitions of technical terms.

## Reading Order

Cover Note > Reasoning > GTM Presentation > Financial Model > Feasibility Study > Underwriting Guidelines > Base Rates > Policy Forms

## Key Assumptions


| Assumption             | Value                                                  |
| ---------------------- | ------------------------------------------------------ |
| Claim frequency        | 2.0%-5.0% by risk tier                                 |
| Average severity       | $120K-$250K by risk tier                               |
| Loss costs             | LEV-based at $100K basic limit                         |
| Blended avg premium    | $6,003/member                                          |
| All-in load            | 20% UW + 10% mgmt fee + 5% reinsurance + 5% DCCE = 40% |
| Permissible loss ratio | 60%                                                    |
| Actual loss ratio      | 30%-34% (Year 1-5)                                     |
| Initial capital        | $1,000,000                                             |
| Members                | 30 (Year 1) to 175 (Year 5)                            |
| Domicile               | Georgia                                                |


Loss ratio of ~30% reflects basic-limit loss projection against blended-limit premiums; a fully limit-blended approach produces ~60%. See Pro Forma Technical Note in 04_Feasibility_Study_v1.xlsx.

## Material Gaps

1. **No proprietary claims data.** All loss assumptions from public benchmarks. Corgi's data would enable calibration to actual tech company experience.
2. **Loss ratio methodology.** Basic-limit losses against blended-limit premiums embeds ~30% vs 60% conservatism. Limit-blended approach is a Year 2 refinement.
3. **Actuarial opinion unsigned.** Requires FCAS/ACAS + MAAA signature before submission.
4. **Reinsurance terms indicative.** XoL parameters are estimates. Final terms require broker placement. Aggregate excess recommended but not yet structured.
5. **State exception pages not developed.** Each operating state may require additional disclosures beyond the mandatory RRG notice.
6. **Monte Carlo limitations.** Simulation uses uncapped severities without policy limits or reinsurance recoveries. Results are a conservative upper bound.

