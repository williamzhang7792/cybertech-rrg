"""Generates 02_Base_Rates_v1.xlsx (7 sheets: assumptions through premium calculator)."""

from __future__ import annotations

from openpyxl import Workbook
from openpyxl.styles import Alignment, PatternFill
from openpyxl.utils import get_column_letter

import config as cfg
from models.loss_model import _lev, _lognormal_params, compute_loss_cost
from models.rate_engine import (
    build_rate_table,
    compute_all_ilf_tables,
    compute_final_premium,
    compute_ilf,
    ilf_methodology_text,
)
from builders._styles import (
    BODY_FONT,
    CURRENCY_FMT,
    LIGHT_BLUE,
    LIGHT_GRAY,
    SOURCE_FILL,
    SOURCE_FONT,
    METHODOLOGY_FONT,
    NUMBER_FMT,
    PCT_FMT,
    RATIO_FMT,
    SUBHEADER_FONT,
    THIN_BORDER,
    add_open_items_section,
    add_sources_section,
    auto_width,
    freeze_panes,
    style_body_cell,
    style_input_cell,
    write_header_row,
    write_label_value,
    write_source_cell,
    write_subheader_row,
    write_title,
)


def build(output_path: str) -> None:
    wb = Workbook()

    _build_assumptions(wb)
    _build_loss_cost(wb)
    _build_expense_load(wb)
    _build_rate_tables(wb)
    _build_ilf(wb)
    _build_schedule_rating(wb)
    _build_premium_calculator(wb)

    # Remove default empty sheet created by openpyxl
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    wb.save(output_path)


# sheet 1: assumptions

def _build_assumptions(wb: Workbook) -> None:
    ws = wb.create_sheet("Assumptions")
    S = cfg.SRC
    r = 1

    write_title(ws, r, 1, "CyberTech RRG — Base Rate Assumptions")
    r += 2

    # risk tiers
    write_subheader_row(ws, r, ["Parameter", "Tier 1", "Tier 2", "Tier 3", "Source"])
    r += 1
    params = [
        ("Tier Name", "name", None, S["tier_name"]),
        ("Description", "description", None, S["tier_description"]),
        ("Annual Frequency", "frequency", PCT_FMT, S["tier_frequency"]),
        ("Severity Mean", "severity_mean", CURRENCY_FMT, S["tier_severity"]),
        ("Severity CV", "severity_cv", RATIO_FMT, S["tier_cv"]),
    ]
    src_col = 5  # col E for tier rows
    for label, key, fmt, src in params:
        ws.cell(row=r, column=1, value=label).font = BODY_FONT
        ws.cell(row=r, column=1).border = THIN_BORDER
        for i, tid in enumerate(sorted(cfg.TIERS)):
            cell = ws.cell(row=r, column=2 + i, value=cfg.TIERS[tid][key])
            cell.font = BODY_FONT
            cell.border = THIN_BORDER
            cell.fill = LIGHT_BLUE
            if fmt:
                cell.number_format = fmt
        write_source_cell(ws, r, src_col, src)
        r += 1

    r += 1
    write_label_value(ws, r, "Tier Mix — Tier 1", cfg.TIER_MIX[1], PCT_FMT, True)
    write_source_cell(ws, r, 3, S["tier_mix"])
    r += 1
    write_label_value(ws, r, "Tier Mix — Tier 2", cfg.TIER_MIX[2], PCT_FMT, True)
    write_source_cell(ws, r, 3, S["tier_mix"])
    r += 1
    write_label_value(ws, r, "Tier Mix — Tier 3", cfg.TIER_MIX[3], PCT_FMT, True)
    write_source_cell(ws, r, 3, S["tier_mix"])
    r += 1

    # limits
    r += 1
    write_label_value(ws, r, "Basic Limit", cfg.BASIC_LIMIT, CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, S["basic_limit"])
    r += 1
    for i, lim in enumerate(cfg.LIMITS):
        write_label_value(ws, r, f"Limit Option {i+1}", lim, CURRENCY_FMT, True)
        write_source_cell(ws, r, 3, S["limit_options"])
        r += 1

    # expected limit mix
    r += 1
    for lim, weight in cfg.EXPECTED_LIMIT_MIX.items():
        write_label_value(ws, r, f"Limit Mix: ${lim:,.0f}", weight, PCT_FMT, True)
        write_source_cell(ws, r, 3, S["expected_limit_mix"])
        r += 1

    # expense components
    r += 1
    for name, val in cfg.EXPENSE_COMPONENTS.items():
        write_label_value(ws, r, name, val, PCT_FMT, True)
        write_source_cell(ws, r, 3, S["expense_components"])
        r += 1
    write_label_value(ws, r, "Profit Load", cfg.PROFIT_LOAD, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["profit_load"])
    r += 1
    write_label_value(ws, r, "Total UW Expense Ratio", cfg.TOTAL_EXPENSE_RATIO, PCT_FMT)
    write_source_cell(ws, r, 3, S["total_expense_ratio"])
    r += 1
    write_label_value(ws, r, "UW Expense Load Factor (1/(1-UW%))", cfg.EXPENSE_LOAD_FACTOR, RATIO_FMT)
    write_source_cell(ws, r, 3, S["expense_load_factor"])
    r += 1

    # rrg loads
    r += 1
    write_label_value(ws, r, "Management Fee", cfg.MGMT_FEE, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["mgmt_fee"])
    r += 1
    write_label_value(ws, r, "Reinsurance Cost", cfg.REINSURANCE_COST, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["reinsurance_cost"])
    r += 1
    write_label_value(ws, r, "DCCE Ratio", cfg.DCCE_RATIO, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["dcce_ratio"])
    r += 1

    # all-in load
    r += 1
    write_label_value(ws, r, "ALL-IN LOAD RATIO (UW+Mgmt+Reins+DCCE)", cfg.ALL_IN_LOAD_RATIO, PCT_FMT)
    write_source_cell(ws, r, 3, S["all_in_load_ratio"])
    r += 1
    write_label_value(ws, r, "Permissible Loss Ratio", cfg.PERMISSIBLE_LOSS_RATIO, PCT_FMT)
    write_source_cell(ws, r, 3, S["permissible_lr"])
    r += 1
    write_label_value(ws, r, "ALL-IN LOAD FACTOR (1/(1-All%))", cfg.ALL_IN_LOAD_FACTOR, RATIO_FMT)
    write_source_cell(ws, r, 3, S["all_in_load_factor"])
    r += 1

    # size factors
    r += 1
    ws.cell(row=r, column=1, value="SIZE RELATIVITY FACTORS").font = BODY_FONT
    r += 1
    for label, sf in cfg.SIZE_FACTORS.items():
        write_label_value(ws, r, label, sf, RATIO_FMT, True)
        write_source_cell(ws, r, 3, S["size_factors"])
        r += 1

    add_sources_section(ws, r, [
        "[Source: SELC-132037951, pp. 25, 34-35, 43-44 — Selective Insurance Cyber Liability rate filing]",
        "[Source: STNA-132007333, pp. 2, 136, 204 — tech company classification]",
        "[Source: STNA-132007333, pp. 2, 230-231 — rate development "
        "methodology citing Great American precedent]",
        "[Source: FCCS-133154366, pp. 9-13 — FCCI Cyber Suite rate table structure]",
        "[Source: PICA RRG Rating Manual (SERT-5SSLYN344), pp. 2-9 — insured classification, premium computation, limits]",
        "[Source: IBM Cost of a Data Breach Report (2024), NetDiligence Cyber Claims Study (2024) — severity data (industry reports; page numbers N/A)]",
    ])

    auto_width(ws)
    freeze_panes(ws, "B2")


# sheet 2: loss cost model

def _build_loss_cost(wb: Workbook) -> None:
    ws = wb.create_sheet("Loss Cost Model")
    r = 1

    write_title(ws, r, 1, "Loss Cost Model — CyberTech RRG")
    r += 1
    ws.cell(row=r, column=1,
            value=f"Loss Cost = Annual Frequency \u00d7 LEV(${cfg.BASIC_LIMIT:,.0f}) "
                  "[Source: SELC-132037951, Exhibit B, p. 43]").font = BODY_FONT
    r += 2

    # Header
    headers = ["Tier", "Name", "Annual Frequency",
               f"LEV at Basic Limit (${cfg.BASIC_LIMIT:,.0f})",
               "Loss Cost ($)"]
    write_header_row(ws, r, headers)
    header_row = r
    r += 1

    for tid in sorted(cfg.TIERS):
        t = cfg.TIERS[tid]
        ws.cell(row=r, column=1, value=tid)
        style_body_cell(ws, r, 1)
        ws.cell(row=r, column=2, value=t["name"])
        style_body_cell(ws, r, 2)

        ws.cell(row=r, column=3, value=t["frequency"])
        style_body_cell(ws, r, 3, PCT_FMT)

        mu, sigma = _lognormal_params(t["severity_mean"], t["severity_cv"])
        lev_val = round(_lev(cfg.BASIC_LIMIT, mu, sigma), 2)
        ws.cell(row=r, column=4, value=lev_val)
        style_body_cell(ws, r, 4, CURRENCY_FMT)

        # Live formula: Loss Cost = Frequency × LEV
        fc = get_column_letter(3)
        sc = get_column_letter(4)
        ws.cell(row=r, column=5, value=f"={fc}{r}*{sc}{r}")
        style_body_cell(ws, r, 5, CURRENCY_FMT)

        r += 1

    # Weighted average loss cost
    r += 1
    ws.cell(row=r, column=1, value="Weighted Avg Loss Cost").font = BODY_FONT
    # Formula: SUMPRODUCT of tier mix × loss costs
    tier_rows = list(range(header_row + 1, header_row + 1 + len(cfg.TIERS)))
    mix_values = [cfg.TIER_MIX[tid] for tid in sorted(cfg.TIERS)]
    # Build SUMPRODUCT manually: =mix1*E6 + mix2*E7 + mix3*E8
    parts = []
    for mix_val, tr in zip(mix_values, tier_rows):
        parts.append(f"{mix_val}*E{tr}")
    ws.cell(row=r, column=5, value="=" + "+".join(parts))
    style_body_cell(ws, r, 5, CURRENCY_FMT)

    r += 2
    note_text = (
        f"Loss costs are computed using Limited Expected Values (LEV) at the "
        f"${cfg.BASIC_LIMIT:,.0f} basic limit, consistent with the ILF framework. "
        f"This ensures base premiums reflect only losses within the basic limit, "
        f"with higher limits priced via Increased Limits Factors. "
        f"[Source: SELC-132037951, Exhibit B, p. 43 \u2014 lognormal severity approach]"
    )
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    cell = ws.cell(row=r, column=1, value=note_text)
    cell.font = SOURCE_FONT
    cell.fill = SOURCE_FILL
    cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 45

    r += 2
    add_sources_section(ws, r, [
        "[Source: SELC-132037951, Exhibit B, p. 43 \u2014 frequency/severity methodology]",
        "[Source: IBM Cost of a Data Breach Report (2024), NetDiligence Cyber Claims Study (2024) \u2014 severity "
        "updated from Kaspersky Lab, 'Damage Control' (2015, as cited in SELC-132037951) (industry reports; page numbers N/A)]",
        "[Source: NAIC Cybersecurity Supplement (2015, as cited in SELC-132037951) \u2014 frequency baseline, "
        "adjusted upward for tech sector exposure (industry report; page numbers N/A)]",
    ])

    auto_width(ws)
    freeze_panes(ws)


# sheet 3: expense load

def _build_expense_load(wb: Workbook) -> None:
    ws = wb.create_sheet("Expense Load")
    r = 1

    write_title(ws, r, 1, "Expense Load — IEE-Style Breakdown")
    r += 1
    ws.cell(row=r, column=1,
            value="[Source: SELC-132037951, Exhibit A, p. 44 — Incurred Expense "
                  "Experience]").font = BODY_FONT
    r += 2

    # Comparison table: Selective vs CyberTech RRG
    headers = ["Expense Component", "Selective (SELC-132037951)",
               "CyberTech RRG [modified]", "Rationale for Adjustment"]
    write_header_row(ws, r, headers)
    r += 1

    selective_pcts = {
        "Commission": 0.2008,
        "Other Acquisition": 0.0584,
        "General Expenses": 0.0794,
        "Taxes, Licenses & Fees": 0.0177,
    }
    rationales = {
        "Commission": "RRG uses direct distribution; no traditional broker channel",
        "Other Acquisition": "Slightly below Selective; tech-enabled onboarding",
        "General Expenses": "Lower overhead via technology platform",
        "Taxes, Licenses & Fees": "Selective 1.77%; PICA ~2.5%; CyberTech 2.0% reflects GA fee schedule",
    }

    expense_start = r
    for name, rrg_val in cfg.EXPENSE_COMPONENTS.items():
        ws.cell(row=r, column=1, value=name)
        style_body_cell(ws, r, 1)

        ws.cell(row=r, column=2, value=selective_pcts.get(name, 0))
        style_body_cell(ws, r, 2, PCT_FMT)

        ws.cell(row=r, column=3, value=rrg_val)
        style_body_cell(ws, r, 3, PCT_FMT)
        style_input_cell(ws, r, 3)

        ws.cell(row=r, column=4, value=rationales.get(name, ""))
        style_body_cell(ws, r, 4)
        r += 1
    expense_end = r - 1

    # Profit load
    ws.cell(row=r, column=1, value="Profit & Contingency Load")
    style_body_cell(ws, r, 1)
    ws.cell(row=r, column=2, value=0.0)
    style_body_cell(ws, r, 2, PCT_FMT)
    ws.cell(row=r, column=3, value=cfg.PROFIT_LOAD)
    style_body_cell(ws, r, 3, PCT_FMT)
    ws.cell(row=r, column=4, value="RRGs return surplus to members")
    style_body_cell(ws, r, 4)
    profit_row = r
    r += 1

    # Total row with formula
    ws.cell(row=r, column=1, value="TOTAL EXPENSE RATIO")
    style_body_cell(ws, r, 1)
    ws.cell(row=r, column=1).font = BODY_FONT

    sel_sum = f"=SUM(B{expense_start}:B{profit_row})"
    ws.cell(row=r, column=2, value=sel_sum)
    style_body_cell(ws, r, 2, PCT_FMT)

    rrg_sum = f"=SUM(C{expense_start}:C{profit_row})"
    ws.cell(row=r, column=3, value=rrg_sum)
    style_body_cell(ws, r, 3, PCT_FMT)
    total_row = r
    r += 2

    # UW Expense Load Factor
    ws.cell(row=r, column=1, value="UW EXPENSE LOAD FACTOR")
    style_body_cell(ws, r, 1)
    ws.cell(row=r, column=2, value=f"=1/(1-B{total_row})")
    style_body_cell(ws, r, 2, RATIO_FMT)
    ws.cell(row=r, column=3, value=f"=1/(1-C{total_row})")
    style_body_cell(ws, r, 3, RATIO_FMT)
    r += 2

    # All-in load factor (RRG-specific: includes mgmt fee, reinsurance, DCCE)
    ws.cell(row=r, column=1, value="ALL-IN LOAD (adds Mgmt Fee, Reins, DCCE)")
    style_body_cell(ws, r, 1)
    ws.cell(row=r, column=1).font = BODY_FONT
    r += 1

    rrg_loads = [
        ("Management Fee (RRG admin)", cfg.MGMT_FEE),
        ("Reinsurance Cost (XoL cession)", cfg.REINSURANCE_COST),
        ("DCCE (Defense & Cost Containment)", cfg.DCCE_RATIO),
    ]
    rrg_start = r
    for name, val in rrg_loads:
        ws.cell(row=r, column=1, value=name)
        style_body_cell(ws, r, 1)
        ws.cell(row=r, column=3, value=val)
        style_body_cell(ws, r, 3, PCT_FMT)
        style_input_cell(ws, r, 3)
        r += 1
    rrg_end = r - 1

    ws.cell(row=r, column=1, value="TOTAL ALL-IN LOAD RATIO")
    style_body_cell(ws, r, 1)
    ws.cell(row=r, column=1).font = BODY_FONT
    ws.cell(row=r, column=3,
            value=f"=C{total_row}+SUM(C{rrg_start}:C{rrg_end})")
    style_body_cell(ws, r, 3, PCT_FMT)
    all_in_total_row = r
    r += 1

    ws.cell(row=r, column=1, value="PERMISSIBLE LOSS RATIO")
    style_body_cell(ws, r, 1)
    ws.cell(row=r, column=3, value=f"=1-C{all_in_total_row}")
    style_body_cell(ws, r, 3, PCT_FMT)
    r += 1

    ws.cell(row=r, column=1, value="ALL-IN LOAD FACTOR")
    style_body_cell(ws, r, 1)
    ws.cell(row=r, column=1).font = BODY_FONT
    ws.cell(row=r, column=3, value=f"=1/(1-C{all_in_total_row})")
    style_body_cell(ws, r, 3, RATIO_FMT)

    r += 1
    add_sources_section(ws, r, [
        "[Source: SELC-132037951, Exhibit A, p. 44 — IEE expense derivation]",
        "[Source: PICA RRG 5-Year Exhibit, SERT-5SSLYN344, p. 1 — countrywide expenses ~24.5%]",
        "[modified] RRG expense ratios reduced to reflect direct "
        "distribution and tech-enabled operations",
        "[Source: CAS Forum Winter 2005, Conway — 'Ratemaking for Captives and Alternative Market Vehicles', Sec 5 — fronting/management fees 10-12%]",
    ])

    auto_width(ws)
    freeze_panes(ws)


# sheet 4: rate tables

def _build_rate_tables(wb: Workbook) -> None:
    ws = wb.create_sheet("Rate Tables")
    r = 1

    write_title(ws, r, 1, "Rate Tables — CyberTech RRG")
    r += 1
    ws.cell(row=r, column=1,
            value="Final Premium = Base Premium × ILF × Size Factor "
                  "× (1 + Schedule Mod)"
            ).font = BODY_FONT
    r += 1
    ws.cell(row=r, column=1,
            value="Base Premium = Loss Cost × All-In Load Factor, where "
                  "All-In Load Factor = 1 / (1 − UW Expenses − Mgmt Fee "
                  "− Reinsurance − DCCE)"
            ).font = BODY_FONT
    r += 2

    # section a base premiums by tier
    write_subheader_row(ws, r, [
        f"Section A: Base Premiums at Basic Limit (${cfg.BASIC_LIMIT:,.0f})", "", "", ""])
    r += 1
    headers_a = ["Tier", "Loss Cost ($)", "All-In Load Factor",
                 "Base Premium ($)"]
    write_header_row(ws, r, headers_a)
    header_a_row = r
    r += 1

    for tid in sorted(cfg.TIERS):
        t = cfg.TIERS[tid]
        ws.cell(row=r, column=1, value=f"Tier {tid}: {t['name']}")
        style_body_cell(ws, r, 1)

        loss_cost = compute_loss_cost(tid)
        ws.cell(row=r, column=2, value=loss_cost)
        style_body_cell(ws, r, 2, CURRENCY_FMT)

        ws.cell(row=r, column=3, value=cfg.ALL_IN_LOAD_FACTOR)
        style_body_cell(ws, r, 3, RATIO_FMT)

        # Formula: Loss Cost × All-In Load Factor
        ws.cell(row=r, column=4, value=f"=B{r}*C{r}")
        style_body_cell(ws, r, 4, CURRENCY_FMT)
        r += 1

    base_prem_rows = {
        tid: header_a_row + i + 1
        for i, tid in enumerate(sorted(cfg.TIERS))
    }

    # section b all-in load decomposition
    r += 2
    write_subheader_row(ws, r, [
        "Section B: All-In Load Factor Decomposition", "", "", ""])
    r += 1
    write_label_value(ws, r, "UW Expense Ratio", cfg.TOTAL_EXPENSE_RATIO, PCT_FMT, True)
    r += 1
    write_label_value(ws, r, "Management Fee", cfg.MGMT_FEE, PCT_FMT, True)
    r += 1
    write_label_value(ws, r, "Reinsurance Cost", cfg.REINSURANCE_COST, PCT_FMT, True)
    r += 1
    write_label_value(ws, r, "DCCE Ratio", cfg.DCCE_RATIO, PCT_FMT, True)
    r += 1
    write_label_value(ws, r, "Total Non-Loss Load", cfg.ALL_IN_LOAD_RATIO, PCT_FMT)
    r += 1
    write_label_value(ws, r, "Permissible Loss Ratio", cfg.PERMISSIBLE_LOSS_RATIO, PCT_FMT)
    r += 1
    write_label_value(ws, r, "All-In Load Factor", cfg.ALL_IN_LOAD_FACTOR, RATIO_FMT)
    r += 1

    # section c full rate pages
    r += 2
    write_subheader_row(ws, r, [
        "Section C: Full Rate Pages — Premium by Tier × Limit × Size",
        "", "", "", "", "", "", "", ""])
    r += 1
    ws.cell(row=r, column=1,
            value="[Source: Rate table structure adapted from "
                  "FCCS-133154366, pp. 5-12 (FCCI Cyber Suite)]").font = BODY_FONT
    r += 2

    ilfs = compute_all_ilf_tables()
    size_labels = list(cfg.SIZE_FACTORS.keys())
    size_vals = list(cfg.SIZE_FACTORS.values())

    for tid in sorted(cfg.TIERS):
        t = cfg.TIERS[tid]
        ws.cell(row=r, column=1,
                value=f"TIER {tid}: {t['name'].upper()}")
        style_body_cell(ws, r, 1)
        ws.cell(row=r, column=1).font = BODY_FONT
        r += 1

        rate_headers = ["Limit", "ILF"] + size_labels
        write_header_row(ws, r, rate_headers)
        r += 1

        # Size factors row for reference
        ws.cell(row=r, column=1, value="Size Factor →")
        style_body_cell(ws, r, 1)
        ws.cell(row=r, column=2, value="")
        style_body_cell(ws, r, 2)
        sf_row = r
        for si, sf in enumerate(size_vals):
            ws.cell(row=r, column=3 + si, value=sf)
            style_body_cell(ws, r, 3 + si, RATIO_FMT)
            style_input_cell(ws, r, 3 + si)
        r += 1

        base_prem_row = base_prem_rows[tid]

        rate_total_cols = 2 + len(size_vals)
        for lim_idx, lim in enumerate(cfg.LIMITS):
            ws.cell(row=r, column=1, value=lim)
            style_body_cell(ws, r, 1, CURRENCY_FMT)

            ilf_val = ilfs[tid][lim]
            ws.cell(row=r, column=2, value=round(ilf_val, 4))
            style_body_cell(ws, r, 2, '0.0000')

            ilf_col = get_column_letter(2)
            for si in range(len(size_vals)):
                sf_col = get_column_letter(3 + si)
                formula = (
                    f"=D${base_prem_row}"
                    f"*{ilf_col}{r}"
                    f"*{sf_col}${sf_row}"
                )
                ws.cell(row=r, column=3 + si, value=formula)
                style_body_cell(ws, r, 3 + si, CURRENCY_FMT)
            if lim_idx % 2 == 0:
                for c in range(1, rate_total_cols + 1):
                    cell = ws.cell(row=r, column=c)
                    if cell.fill == PatternFill():
                        cell.fill = LIGHT_GRAY
            r += 1

        r += 2  # spacing between tiers

    r = add_sources_section(ws, r, [
        "[Source: SELC-132037951, Rule 7016.23, pp. 34-35 — base rates and size relativities]",
        "[Source: SELC-132037951, Rule 7016.22, p. 34 — premium determination formula]",
        "[Source: FCCS-133154366, pp. 5-12 — rate table format and structure]",
        "[Source: STNA-132007333, pp. 2, 136, 204 — tech company classification, revenue sizing]",
        "[Source: PICA RRG Rating Manual (SERT-5SSLYN344), pp. 2-9 — RRG rating manual structure]",
    ])

    add_open_items_section(ws, r, [
        "[OPEN] Rate pages require appointed actuary sign-off before filing with GA OCI",
        "[OPEN] State exception pages to be developed for each operating state "
        "per regulatory requirements",
    ])

    auto_width(ws)
    freeze_panes(ws)


# sheet 5: increased limits factors

def _build_ilf(wb: Workbook) -> None:
    ws = wb.create_sheet("Increased Limits Factors")
    r = 1

    write_title(ws, r, 1, "Increased Limits Factors (ILFs)")
    r += 2

    # methodology block
    methodology = ilf_methodology_text()
    for line in methodology:
        ws.cell(row=r, column=1, value=line).font = METHODOLOGY_FONT
        r += 1
    r += 2

    # ilf tables by tier
    ilfs = compute_all_ilf_tables()

    # Combined table: Limit | Tier 1 ILF | Tier 2 ILF | Tier 3 ILF
    headers = ["Limit"] + [
        f"Tier {tid}: {cfg.TIERS[tid]['name']}"
        for tid in sorted(cfg.TIERS)
    ]
    write_header_row(ws, r, headers)
    r += 1

    for lim in cfg.LIMITS:
        ws.cell(row=r, column=1, value=lim)
        style_body_cell(ws, r, 1, CURRENCY_FMT)
        for i, tid in enumerate(sorted(cfg.TIERS)):
            ws.cell(row=r, column=2 + i, value=round(ilfs[tid][lim], 6))
            style_body_cell(ws, r, 2 + i, '0.000000')
        r += 1

    r += 1
    ws.cell(row=r, column=1,
            value=f"Basic Limit: ${cfg.BASIC_LIMIT:,.0f} — ILF = 1.000000 "
                  "by definition").font = BODY_FONT

    r += 1
    add_sources_section(ws, r, [
        "[Source: SELC-132037951, Exhibit B, p. 43 — ILF derivation "
        "using lognormal severity]",
        "[Source: CAS Forum Winter 2005, Conway — 'Ratemaking for Captives and Alternative Market Vehicles', Sec 5]",
        "Values computed via Python 3 / scipy.stats.norm.cdf. "
        "See methodology block above to reproduce.",
    ])

    auto_width(ws)
    freeze_panes(ws)


# sheet 6: schedule rating

def _build_schedule_rating(wb: Workbook) -> None:
    ws = wb.create_sheet("Schedule Rating")
    r = 1

    write_title(ws, r, 1, "Schedule Rating Plan — CyberTech RRG")
    r += 2

    ws.cell(row=r, column=1,
            value=f"Maximum combined schedule modification: "
                  f"±{cfg.SCHEDULE_RATING_MAX:.0%}").font = BODY_FONT
    r += 1
    ws.cell(row=r, column=1,
            value="[Source: SELC-132037951, Rule 7016.23E, p. 37 and "
                  "PICA RRG Rating Manual, SERT-5SSLYN344, p. 6]").font = BODY_FONT
    r += 2

    headers = ["Rating Factor", "Minimum Credit", "Maximum Debit",
               "Underwriter Guidance"]
    write_header_row(ws, r, headers)
    r += 1

    guidance = [
        "SOC-2 Type II = max credit; no MFA = debit. "
        "[Based on PHLX-131804819, pp. 5-9 \u2014 underwriting guidelines]",
        "PHI/PII > 100K records = debit; anonymized only = credit",
        "0 claims in 3 yrs = credit; 2+ claims = debit",
        "Documented & tested plan = credit; no plan = debit",
        "Formal vendor assessment program = credit; none = debit",
        "Annual training with phishing tests = credit; none = debit",
    ]

    per_factor_max = cfg.SCHEDULE_RATING_MAX / len(cfg.SCHEDULE_RATING_FACTORS)

    for i, factor in enumerate(cfg.SCHEDULE_RATING_FACTORS):
        ws.cell(row=r, column=1, value=factor)
        style_body_cell(ws, r, 1)

        ws.cell(row=r, column=2, value=-per_factor_max)
        style_body_cell(ws, r, 2, PCT_FMT)

        ws.cell(row=r, column=3, value=per_factor_max)
        style_body_cell(ws, r, 3, PCT_FMT)

        ws.cell(row=r, column=4, value=guidance[i] if i < len(guidance) else "")
        style_body_cell(ws, r, 4)
        r += 1

    # Total row
    r += 1
    ws.cell(row=r, column=1, value="COMBINED MAXIMUM").font = BODY_FONT
    ws.cell(row=r, column=2, value=-cfg.SCHEDULE_RATING_MAX)
    style_body_cell(ws, r, 2, PCT_FMT)
    ws.cell(row=r, column=3, value=cfg.SCHEDULE_RATING_MAX)
    style_body_cell(ws, r, 3, PCT_FMT)

    r += 1
    add_sources_section(ws, r, [
        "[Source: SELC-132037951, Rule 7016.23E, p. 37 — schedule rating ±25%]",
        "[Source: PICA RRG Rating Manual, SERT-5SSLYN344, p. 6 — schedule rating ±25% combined max]",
        "[modified] Factors adapted for cyber-specific risk characteristics; "
        "Selective's original factors were general liability",
        "[Source: PHLX-131804819, pp. 5-9 — underwriting guidelines structure]",
    ])

    auto_width(ws)
    freeze_panes(ws)


# sheet 7: premium calculator

def _build_premium_calculator(wb: Workbook) -> None:
    ws = wb.create_sheet("Premium Calculator")
    r = 1

    write_title(ws, r, 1, "Premium Calculator — Worked Example")
    r += 1
    ws.cell(row=r, column=1,
            value="[Source: Premium determination formula per "
                  "SELC-132037951, Rule 7016.22, p. 34]").font = BODY_FONT
    r += 2

    # sample member inputs
    ws.cell(row=r, column=1, value="SAMPLE MEMBER INPUTS").font = SUBHEADER_FONT
    r += 1

    sample_tier = 1
    sample_limit = 500_000
    sample_size_label = "$5M - $10M revenue"
    sample_size_factor = cfg.SIZE_FACTORS[sample_size_label]
    sample_schedule = -0.05
    t = cfg.TIERS[sample_tier]

    write_label_value(ws, r, "Selected Tier", sample_tier, NUMBER_FMT, True)
    r += 1
    write_label_value(ws, r, "Tier Name", t["name"])
    r += 1
    write_label_value(ws, r, "Selected Limit", sample_limit, CURRENCY_FMT, True)
    r += 1
    write_label_value(ws, r, "Revenue Band", sample_size_label)
    r += 1
    write_label_value(ws, r, "Schedule Modification", sample_schedule, PCT_FMT, True)
    sched_row = r
    r += 2

    # rating parameters
    ws.cell(row=r, column=1, value="RATING PARAMETERS").font = SUBHEADER_FONT
    r += 1

    write_label_value(ws, r, "Step 1: Annual Frequency", t["frequency"], PCT_FMT, True)
    freq_row = r
    r += 1

    mu, sigma = _lognormal_params(t["severity_mean"], t["severity_cv"])
    lev_basic = round(_lev(cfg.BASIC_LIMIT, mu, sigma), 2)
    write_label_value(ws, r, f"Step 2: LEV at Basic Limit (${cfg.BASIC_LIMIT:,.0f})",
                      lev_basic, CURRENCY_FMT, True)
    sev_row = r
    r += 1

    ws.cell(row=r, column=1,
            value="Step 3: Loss Cost (Freq \u00d7 LEV)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2, value=f"=B${freq_row}*B${sev_row}")
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    loss_cost_row = r
    r += 1

    write_label_value(ws, r, "Step 4: All-In Load Factor",
                      cfg.ALL_IN_LOAD_FACTOR, RATIO_FMT, True)
    load_factor_row = r
    r += 1

    ws.cell(row=r, column=1,
            value="Step 5: Base Premium (Loss Cost \u00d7 Load Factor)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2, value=f"=B${loss_cost_row}*B${load_factor_row}")
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    base_prem_row = r
    r += 1

    ilf_val = compute_ilf(t["severity_mean"], t["severity_cv"], sample_limit)
    write_label_value(ws, r, f"Step 6: ILF at ${sample_limit:,.0f} Limit",
                      round(ilf_val, 6), '0.000000', True)
    ilf_row = r
    r += 1

    write_label_value(ws, r, f"Step 7: Size Factor ({sample_size_label})",
                      sample_size_factor, RATIO_FMT, True)
    sf_row = r
    r += 1

    ws.cell(row=r, column=1, value="Step 8: Schedule Modification").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2, value=f"=B${sched_row}")
    style_body_cell(ws, r, 2, PCT_FMT)
    sched_ref_row = r
    r += 2

    # final premium
    ws.cell(row=r, column=1, value="FINAL PREMIUM").font = SUBHEADER_FONT
    r += 1

    ws.cell(row=r, column=1, value="Premium before Schedule Mod").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=B${base_prem_row}*B${ilf_row}*B${sf_row}")
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    pre_sched_row = r
    r += 1

    ws.cell(row=r, column=1,
            value="Final Premium (incl Schedule Mod)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=B${pre_sched_row}*(1+B${sched_ref_row})")
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    final_row = r
    r += 2

    # verification
    ws.cell(row=r, column=1, value="VERIFICATION").font = SUBHEADER_FONT
    r += 1

    verify_val = compute_final_premium(
        sample_tier, sample_limit, sample_size_factor, sample_schedule
    )
    write_label_value(ws, r, "Expected (rate engine)", round(verify_val, 2),
                      CURRENCY_FMT)
    verify_row = r
    r += 1

    ws.cell(row=r, column=1, value="Match Status").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f'=IF(ABS(B${final_row}-B${verify_row})<1,'
                  f'"\u2713 VERIFIED","\u2717 MISMATCH")')
    style_body_cell(ws, r, 2)
    r += 2

    ws.cell(row=r, column=1,
            value="Formula: Final Premium = Loss Cost \u00d7 All-In Load Factor "
                  "\u00d7 ILF \u00d7 Size Factor \u00d7 (1 + Schedule Mod)"
            ).font = BODY_FONT
    r += 1

    add_sources_section(ws, r, [
        "[Source: SELC-132037951, Rule 7016.22, p. 34 \u2014 premium determination formula]",
        "[Source: SELC-132037951, Exhibit B, p. 43 \u2014 ILF derivation using lognormal severity]",
        "[Source: SELC-132037951, Rule 7016.23B, pp. 34-35 \u2014 size relativity factors]",
        "[Source: SELC-132037951, Rule 7016.23E, p. 37 \u2014 schedule rating \u00b125%]",
    ])

    auto_width(ws)
    freeze_panes(ws, "B2")
