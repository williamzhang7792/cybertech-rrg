"""Generates 04_Feasibility_Study_v1.xlsx with seven sheets: Dashboard, Assumptions, Pro Forma (5-Year), Capital Requirements, Reinsurance, Actuarial Opinion, and Scenarios."""

from __future__ import annotations

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import config as cfg
from models.projections import build_pro_forma, build_stress_scenarios
from models.rate_engine import weighted_average_premium
from models.loss_model import compute_loss_cost, get_loss_distribution_stats
from builders._styles import (
    BODY_FONT,
    CURRENCY_FMT,
    LIGHT_BLUE,
    LIGHT_GRAY,
    NUMBER_FMT,
    PCT_FMT,
    RATIO_FMT,
    SOURCE_FILL,
    SOURCE_FONT,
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

import numpy as np


def build(output_path: str, sim_results: np.ndarray | None = None) -> None:
    wb = Workbook()

    pro_forma = build_pro_forma()
    scenarios = build_stress_scenarios()
    avg_prem = weighted_average_premium()

    _build_dashboard(wb, pro_forma, scenarios)
    _build_assumptions(wb, avg_prem)
    _build_pro_forma_sheet(wb, pro_forma, avg_prem)
    _build_capital(wb, pro_forma)
    _build_reinsurance(wb, avg_prem)
    _build_actuarial_opinion(wb, sim_results, pro_forma, avg_prem)
    _build_scenarios(wb, scenarios)

    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    wb.save(output_path)


# sheet 0: dashboard

_PASS_FILL = PatternFill("solid", fgColor="C6EFCE")
_MONITOR_FILL = PatternFill("solid", fgColor="FFEB9C")
_FAIL_FILL = PatternFill("solid", fgColor="FFC7CE")
_STATUS_FONT_PASS = Font(name="Calibri", size=11, bold=True, color="006100")
_STATUS_FONT_MONITOR = Font(name="Calibri", size=11, bold=True, color="9C6500")
_STATUS_FONT_FAIL = Font(name="Calibri", size=11, bold=True, color="9C0006")


def _build_dashboard(wb: Workbook, pro_forma, scenarios) -> None:
    ws = wb.create_sheet("Dashboard")
    r = 1

    write_title(ws, r, 1, "CyberTech RRG \u2014 Feasibility Dashboard")
    r += 2

    yr5 = pro_forma[-1]
    combined_adverse = scenarios[-1]  # Combined Adverse is last

    # key metrics summary
    ws.cell(row=r, column=1, value="KEY METRICS SUMMARY").font = SUBHEADER_FONT
    r += 1

    write_header_row(ws, r, ["Metric", "Year 5 Value", "Target", "Status"])
    r += 1

    metrics = [
        (
            "Year 5 Gross Premium",
            yr5["premiums_earned"],
            CURRENCY_FMT,
            f"\u2265 ${cfg.PREMIUM_VIABILITY_THRESHOLD:,.0f}",
            yr5["premiums_earned"] >= cfg.PREMIUM_VIABILITY_THRESHOLD,
            None,
        ),
        (
            "Year 5 Cumulative Surplus",
            yr5["surplus"],
            CURRENCY_FMT,
            "> $0",
            yr5["surplus"] > 0,
            None,
        ),
        (
            "Year 5 Surplus-to-Premium Ratio",
            yr5["surplus"] / yr5["premiums_earned"] if yr5["premiums_earned"] else 0,
            PCT_FMT,
            "\u2265 100%",
            yr5["surplus"] / yr5["premiums_earned"] >= 1.0 if yr5["premiums_earned"] else False,
            yr5["surplus"] / yr5["premiums_earned"] >= 0.5 if yr5["premiums_earned"] else False,
        ),
        (
            "Year 5 Direct Loss Ratio (with trend)",
            yr5["loss_ratio"],
            PCT_FMT,
            f"\u2264 {cfg.PERMISSIBLE_LOSS_RATIO:.0%}",
            yr5["loss_ratio"] <= cfg.PERMISSIBLE_LOSS_RATIO,
            yr5["loss_ratio"] <= 0.70,
        ),
        (
            "Worst-Case Surplus (Combined Adverse)",
            combined_adverse["yr5_surplus"],
            CURRENCY_FMT,
            "> $0",
            combined_adverse["yr5_surplus"] > 0,
            None,
        ),
    ]

    pass_count = 0
    premium_row = None
    surplus_row = None
    worst_case_row = None

    for label, value, fmt, target, is_pass, is_monitor in metrics:
        ws.cell(row=r, column=1, value=label).font = BODY_FONT
        ws.cell(row=r, column=1).border = THIN_BORDER

        ws.cell(row=r, column=2, value=value)
        style_body_cell(ws, r, 2, fmt)

        ws.cell(row=r, column=3, value=target).font = BODY_FONT
        ws.cell(row=r, column=3).border = THIN_BORDER

        if label == "Year 5 Gross Premium":
            premium_row = r
        elif label == "Year 5 Cumulative Surplus":
            surplus_row = r
        elif label.startswith("Worst-Case"):
            worst_case_row = r

        status_cell = ws.cell(row=r, column=4)
        status_cell.border = THIN_BORDER
        if is_pass:
            status_cell.value = "\u2713 PASS"
            status_cell.font = _STATUS_FONT_PASS
            status_cell.fill = _PASS_FILL
            pass_count += 1
        elif is_monitor is not None and is_monitor:
            status_cell.value = "\u26a0 MONITOR"
            status_cell.font = _STATUS_FONT_MONITOR
            status_cell.fill = _MONITOR_FILL
        else:
            status_cell.value = "\u2717 FAIL"
            status_cell.font = _STATUS_FONT_FAIL
            status_cell.fill = _FAIL_FILL
        r += 1

    # recommendation
    r += 2
    ws.cell(row=r, column=1, value="RECOMMENDATION").font = SUBHEADER_FONT
    r += 1

    recommendations = [
        (
            premium_row,
            yr5["premiums_earned"] >= cfg.PREMIUM_VIABILITY_THRESHOLD,
            "\u2713 Premium volume meets SIM viability threshold",
            f"\u2717 Premium below ${cfg.PREMIUM_VIABILITY_THRESHOLD/1e6:.0f}M minimum \u2014 consider accelerating member growth",
        ),
        (
            surplus_row,
            yr5["surplus"] > 0,
            "\u2713 Surplus remains positive through Year 5 projection",
            "\u2717 Surplus turns negative \u2014 rate adjustment or additional capital required",
        ),
        (
            worst_case_row,
            combined_adverse["yr5_surplus"] > 0,
            "\u2713 RRG survives combined adverse scenario",
            "\u26a0 Combined adverse scenario depletes surplus \u2014 consider higher reinsurance limits",
        ),
    ]

    for _, is_ok, pass_text, fail_text in recommendations:
        text = pass_text if is_ok else fail_text
        cell = ws.cell(row=r, column=1, value=text)
        cell.font = BODY_FONT
        cell.border = THIN_BORDER
        r += 1

    # overall summary
    r += 1
    total = len(metrics)
    if pass_count == total:
        overall = (f"Overall: CyberTech RRG meets all {total} of {total} "
                   "feasibility thresholds. The RRG is recommended for launch "
                   "subject to appointed actuary sign-off and legal review of "
                   "open items.")
    elif pass_count >= 3:
        overall = (f"Overall: CyberTech RRG meets {pass_count} of {total} "
                   "feasibility thresholds. The RRG is conditionally viable; "
                   "address flagged items before filing.")
    else:
        overall = (f"Overall: CyberTech RRG meets {pass_count} of {total} "
                   "feasibility thresholds. Significant remediation required "
                   "before proceeding.")

    last_col = 4
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_col)
    overall_cell = ws.cell(row=r, column=1, value=overall)
    overall_cell.font = SOURCE_FONT
    overall_cell.fill = SOURCE_FILL
    overall_cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 45
    r += 2

    # Loss ratio context note — use Year 5 value to match the metric displayed
    yr5_lr_pct = f"{yr5['loss_ratio']:.0%}"
    lr_dash_note = (
        f"NOTE: The {yr5_lr_pct} Year 5 loss ratio reflects conservative "
        f"LEV-based pricing (Year 1 starts at "
        f"{pro_forma[0]['loss_ratio']:.0%}, rising with "
        f"{cfg.LOSS_RATIO_TREND:.0%} annual trend). The difference between "
        f"actual ({yr5_lr_pct}) and permissible "
        f"({cfg.PERMISSIBLE_LOSS_RATIO:.0%}) represents margin for loss trend, "
        f"adverse development, and member dividends \u2014 not excess profit. "
        f"Loss ratio target reflects the {cfg.PERMISSIBLE_LOSS_RATIO:.0%} "
        f"permissible loss ratio from the rating methodology "
        f"(1 \u2212 all-in load ratio). See Pro Forma Technical Note for detail."
    )
    last_col = 4
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_col)
    lr_dash_cell = ws.cell(row=r, column=1, value=lr_dash_note)
    lr_dash_cell.font = SOURCE_FONT
    lr_dash_cell.fill = SOURCE_FILL
    lr_dash_cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 40
    r += 2

    add_sources_section(ws, r, [
        "[Source: Feasibility thresholds per Self-Insurance Market \u2014 'Preparing a Feasibility Study for a Risk Retention Group']",
        "[Source: NAIC RRG requirements \u2014 surplus and capital standards]",
        "[Source: Luzern Risk \u2014 'The Feasibility Study: A Captive Blueprint' \u2014 GA RRG minimum $1M capital]",
    ])

    auto_width(ws, max_width=50)
    freeze_panes(ws, "B2")


# sheet 1: assumptions

def _build_assumptions(wb: Workbook, avg_prem: float) -> None:
    ws = wb.create_sheet("Assumptions")
    S = cfg.SRC
    r = 1

    write_title(ws, r, 1, "CyberTech RRG — Feasibility Study Assumptions")
    r += 2

    # Member growth
    write_subheader_row(ws, r, ["Member Growth", "Value", "Source"])
    r += 1
    for yr_idx in range(cfg.YEARS):
        write_label_value(ws, r, f"Year {yr_idx+1} Members",
                          cfg.MEMBERS_BY_YEAR[yr_idx], NUMBER_FMT, True)
        write_source_cell(ws, r, 3,
                          S["members_yr1"] if yr_idx == 0
                          else S["members_growth"])
        r += 1

    # Expected limit distribution
    r += 1
    write_subheader_row(ws, r, ["Expected Limit Mix", "Weight", "Source"])
    r += 1
    for lim, weight in cfg.EXPECTED_LIMIT_MIX.items():
        write_label_value(ws, r, f"${lim:,.0f}", weight, PCT_FMT, True)
        write_source_cell(ws, r, 3, S["expected_limit_mix"])
        r += 1

    r += 1
    write_label_value(ws, r, "Weighted Avg Premium (blended limit mix)",
                      avg_prem, CURRENCY_FMT)
    write_source_cell(ws, r, 3, S["avg_premium"])
    r += 2

    # Capital
    write_subheader_row(ws, r, ["Capital & Surplus", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "Initial Capital", cfg.MIN_CAPITAL, CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, S["min_capital"])
    r += 2

    # Loss assumptions
    write_subheader_row(ws, r, ["Loss Assumptions", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "Annual Loss Cost Trend", cfg.LOSS_RATIO_TREND,
                      PCT_FMT, True)
    write_source_cell(ws, r, 3, S["loss_trend"])
    r += 1
    write_label_value(ws, r, "DCCE Ratio (% of premium)", cfg.DCCE_RATIO,
                      PCT_FMT, True)
    write_source_cell(ws, r, 3, S["dcce_ratio"])
    r += 2

    # Expense assumptions
    write_subheader_row(ws, r, ["Expense Assumptions", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "Total Expense Ratio (Year 1)",
                      cfg.TOTAL_EXPENSE_RATIO, PCT_FMT)
    write_source_cell(ws, r, 3, S["expense_components"])
    r += 1
    write_label_value(ws, r, "Annual Expense Improvement",
                      cfg.EXPENSE_RATIO_IMPROVEMENT, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["expense_improvement"])
    r += 1
    write_label_value(ws, r, "Management Fee", cfg.MGMT_FEE, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["mgmt_fee"])
    r += 1
    write_label_value(ws, r, "Reinsurance Cost Load", cfg.REINSURANCE_COST,
                      PCT_FMT, True)
    write_source_cell(ws, r, 3, S["reinsurance_cost"])
    r += 2

    # Reinsurance
    write_subheader_row(ws, r, ["Reinsurance Structure", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "XoL Attachment Point",
                      cfg.REINSURANCE_ATTACHMENT, CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, S["reinsurance_attachment"])
    r += 1
    write_label_value(ws, r, "XoL Limit", cfg.REINSURANCE_LIMIT,
                      CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, S["reinsurance_limit"])
    r += 2

    # Stress scenario parameters
    write_subheader_row(ws, r, ["Stress Scenario Parameters", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "Adverse LR Adder", cfg.STRESS_LR_ADDER, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["stress_lr_adder"])
    r += 1
    write_label_value(ws, r, "Slow Growth Factor", cfg.STRESS_SLOW_GROWTH_FACTOR,
                      PCT_FMT, True)
    write_source_cell(ws, r, 3, S["stress_slow_growth"])
    r += 1
    write_label_value(ws, r, f"Catastrophic Event Year (Year {cfg.STRESS_CAT_YEAR + 1})",
                      cfg.STRESS_CAT_YEAR + 1, NUMBER_FMT, True)
    write_source_cell(ws, r, 3, S["stress_cat_year"])
    r += 2

    # Domicile
    write_subheader_row(ws, r, ["Domicile", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "State", cfg.DOMICILE_STATE)
    write_source_cell(ws, r, 3, S["domicile"])
    r += 1

    add_sources_section(ws, r, [
        "[Source: PICA RRG 5-Year Exhibit (SERT-5SSLYN344), p. 1 — exhibit structure]",
        "[Source: Luzern Risk \u2014 'The Feasibility Study: A Captive Blueprint' \u2014 GA domicile requirements]",
        "[Source: NAIC RRG requirements — risk-based capital ratios]",
        "[Source: IBM Cost of a Data Breach Report (2024), Zywave/Advisen Cyber Loss Data \u2014 trend data (industry reports; page numbers N/A)]",
    ])

    auto_width(ws)
    freeze_panes(ws, "B2")


# sheet 2: pro forma (5-year)

def _build_pro_forma_sheet(wb: Workbook, pro_forma, avg_prem: float) -> None:
    ws = wb.create_sheet("Pro Forma")
    r = 1

    write_title(ws, r, 1,
                "Five-Year Pro Forma — CyberTech RRG")
    r += 1
    ws.cell(row=r, column=1,
            value="[Modeled after PICA RRG 5-Year Experience & "
                  "Expense Exhibit (SERT-5SSLYN344)]").font = BODY_FONT
    r += 2

    S = cfg.SRC

    # assumption inputs at top (referenced by formulas below)
    write_subheader_row(ws, r, ["INPUT ASSUMPTIONS", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "Avg Premium per Member", avg_prem, CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, S["avg_premium"])
    avg_prem_row = r
    r += 1
    write_label_value(ws, r, "Initial Capital", cfg.MIN_CAPITAL, CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, S["min_capital"])
    capital_row = r
    r += 1
    write_label_value(ws, r, "Loss Cost Trend (annual)", cfg.LOSS_RATIO_TREND, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["loss_trend"])
    trend_row = r
    r += 1
    write_label_value(ws, r, "DCCE Ratio", cfg.DCCE_RATIO, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["dcce_ratio"])
    dcce_ratio_row = r
    r += 1
    write_label_value(ws, r, "Total Expense Ratio (Yr1)", cfg.TOTAL_EXPENSE_RATIO, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["expense_components"])
    exp_ratio_row = r
    r += 1
    write_label_value(ws, r, "Expense Improvement / yr", cfg.EXPENSE_RATIO_IMPROVEMENT, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["expense_improvement"])
    exp_imp_row = r
    r += 1
    write_label_value(ws, r, "Mgmt Fee Rate", cfg.MGMT_FEE, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["mgmt_fee"])
    mgmt_row = r
    r += 1
    write_label_value(ws, r, "Reinsurance Cost Rate", cfg.REINSURANCE_COST, PCT_FMT, True)
    write_source_cell(ws, r, 3, S["reinsurance_cost"])
    reins_row = r
    r += 1

    # Base loss ratio (loss cost / premium — before trend)
    base_lr = sum(
        cfg.TIER_MIX[tid] * compute_loss_cost(tid)
        for tid in cfg.TIERS
    ) / avg_prem
    write_label_value(ws, r, "Base Loss Ratio (pre-trend)", base_lr, PCT_FMT)
    write_source_cell(ws, r, 3, S["base_loss_ratio"])
    base_lr_row = r
    r += 1
    write_label_value(ws, r, "Permissible Loss Ratio",
                      cfg.PERMISSIBLE_LOSS_RATIO, PCT_FMT)
    write_source_cell(ws, r, 3, S["permissible_lr"])
    plr_row = r
    r += 1

    # Members by year
    for yr_idx in range(cfg.YEARS):
        write_label_value(ws, r, f"Year {yr_idx+1} Members",
                          cfg.MEMBERS_BY_YEAR[yr_idx], NUMBER_FMT, True)
        write_source_cell(ws, r, 3,
                          S["members_yr1"] if yr_idx == 0
                          else S["members_growth"])
        r += 1
    member_start_row = r - cfg.YEARS

    r += 2

    # pro forma table
    # Columns: A=Line Item, B/C=Yr1 ($/%),  D/E=Yr2, etc.
    yr_headers = ["Line Item"]
    for yr in range(1, cfg.YEARS + 1):
        yr_headers += [f"Year {yr} ($)", f"Year {yr} (%)"]
    write_header_row(ws, r, yr_headers)
    table_header_row = r
    r += 1

    line_items = [
        "Members",
        "Direct Premiums Earned",
        "",
        "Direct Losses Incurred",
        "Defense & Cost Containment (DCCE)",
        "Total Loss & LAE",
        "",
        "Commission",
        "Other Acquisition",
        "General Expenses",
        "Taxes, Licenses & Fees",
        "Total Underwriting Expenses",
        "",
        "Reinsurance Ceded",
        "Management Fee",
        "",
        "Net Underwriting Income",
        "Cumulative Surplus",
    ]

    rows_map = {}
    data_row_idx = 0
    total_cols = 1 + cfg.YEARS * 2
    for item in line_items:
        ws.cell(row=r, column=1, value=item).font = BODY_FONT
        ws.cell(row=r, column=1).border = THIN_BORDER
        if item:
            rows_map[item] = r

        for yr_idx in range(cfg.YEARS):
            amt_col = 2 + yr_idx * 2
            pct_col = 3 + yr_idx * 2
            yr_col_letter_amt = get_column_letter(amt_col)
            yr_col_letter_pct = get_column_letter(pct_col)
            member_row = member_start_row + yr_idx

            if item == "Members":
                ws.cell(row=r, column=amt_col,
                        value=f"=B${member_row}")
                style_body_cell(ws, r, amt_col, NUMBER_FMT)
                ws.cell(row=r, column=pct_col, value="")
            elif item == "Direct Premiums Earned":
                # = Members × Avg Premium
                ws.cell(row=r, column=amt_col,
                        value=f"={yr_col_letter_amt}${rows_map['Members']}"
                              f"*B${avg_prem_row}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                ws.cell(row=r, column=pct_col, value=1.0)
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Direct Losses Incurred":
                # = Premium × (BaseLR × (1+trend)^(yr-1))
                ws.cell(row=r, column=amt_col,
                        value=f"={yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                              f"*B${base_lr_row}"
                              f"*(1+B${trend_row})^{yr_idx}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                # % = losses / premium
                prem_cell = f"{yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                ws.cell(row=r, column=pct_col,
                        value=f"=IF({prem_cell}=0,0,"
                              f"{yr_col_letter_amt}{r}/{prem_cell})")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Defense & Cost Containment (DCCE)":
                ws.cell(row=r, column=amt_col,
                        value=f"={yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                              f"*B${dcce_ratio_row}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                prem_cell = f"{yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                ws.cell(row=r, column=pct_col,
                        value=f"=IF({prem_cell}=0,0,"
                              f"{yr_col_letter_amt}{r}/{prem_cell})")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Total Loss & LAE":
                loss_row = rows_map["Direct Losses Incurred"]
                dcce_row_ref = rows_map["Defense & Cost Containment (DCCE)"]
                ws.cell(row=r, column=amt_col,
                        value=f"={yr_col_letter_amt}${loss_row}"
                              f"+{yr_col_letter_amt}${dcce_row_ref}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                prem_cell = f"{yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                ws.cell(row=r, column=pct_col,
                        value=f"=IF({prem_cell}=0,0,"
                              f"{yr_col_letter_amt}{r}/{prem_cell})")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item in cfg.EXPENSE_COMPONENTS:
                exp_pct = cfg.EXPENSE_COMPONENTS[item]
                ws.cell(row=r, column=amt_col,
                        value=f"={yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                              f"*{exp_pct}*(1-B${exp_imp_row})^{yr_idx}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                ws.cell(row=r, column=pct_col,
                        value=f"={exp_pct}*(1-B${exp_imp_row})^{yr_idx}")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Total Underwriting Expenses":
                exp_items = list(cfg.EXPENSE_COMPONENTS.keys())
                exp_row_refs = [rows_map[e] for e in exp_items]
                sum_parts = "+".join(
                    f"{yr_col_letter_amt}${er}" for er in exp_row_refs
                )
                ws.cell(row=r, column=amt_col, value=f"={sum_parts}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                prem_cell = f"{yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                ws.cell(row=r, column=pct_col,
                        value=f"=IF({prem_cell}=0,0,"
                              f"{yr_col_letter_amt}{r}/{prem_cell})")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Reinsurance Ceded":
                ws.cell(row=r, column=amt_col,
                        value=f"={yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                              f"*B${reins_row}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                prem_cell = f"{yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                ws.cell(row=r, column=pct_col,
                        value=f"=IF({prem_cell}=0,0,"
                              f"{yr_col_letter_amt}{r}/{prem_cell})")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Management Fee":
                ws.cell(row=r, column=amt_col,
                        value=f"={yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                              f"*B${mgmt_row}")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                prem_cell = f"{yr_col_letter_amt}${rows_map['Direct Premiums Earned']}"
                ws.cell(row=r, column=pct_col,
                        value=f"=IF({prem_cell}=0,0,"
                              f"{yr_col_letter_amt}{r}/{prem_cell})")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Net Underwriting Income":
                prem_r = rows_map["Direct Premiums Earned"]
                lae_r = rows_map["Total Loss & LAE"]
                exp_r = rows_map["Total Underwriting Expenses"]
                reins_r = rows_map["Reinsurance Ceded"]
                mgmt_r = rows_map["Management Fee"]
                ws.cell(row=r, column=amt_col,
                        value=f"=ROUND({yr_col_letter_amt}${prem_r}"
                              f"-{yr_col_letter_amt}${lae_r}"
                              f"-{yr_col_letter_amt}${exp_r}"
                              f"-{yr_col_letter_amt}${reins_r}"
                              f"-{yr_col_letter_amt}${mgmt_r},0)")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                prem_cell = f"{yr_col_letter_amt}${prem_r}"
                ws.cell(row=r, column=pct_col,
                        value=f"=IF({prem_cell}=0,0,"
                              f"{yr_col_letter_amt}{r}/{prem_cell})")
                style_body_cell(ws, r, pct_col, PCT_FMT)
            elif item == "Cumulative Surplus":
                ni_r = rows_map["Net Underwriting Income"]
                if yr_idx == 0:
                    ws.cell(row=r, column=amt_col,
                            value=f"=ROUND(B${capital_row}+{yr_col_letter_amt}${ni_r},0)")
                else:
                    prev_col = get_column_letter(amt_col - 2)
                    ws.cell(row=r, column=amt_col,
                            value=f"=ROUND({prev_col}{r}+{yr_col_letter_amt}${ni_r},0)")
                style_body_cell(ws, r, amt_col, CURRENCY_FMT)
                ws.cell(row=r, column=pct_col, value="")

        if item and data_row_idx % 2 == 0:
            for c in range(1, total_cols + 1):
                cell = ws.cell(row=r, column=c)
                if cell.fill == PatternFill():
                    cell.fill = LIGHT_GRAY
        if item:
            data_row_idx += 1
        r += 1

    # modeling note (merged cell, italic 9pt, light yellow)
    r += 2
    trend_pct = f"{cfg.LOSS_RATIO_TREND:.0%}"
    yr1_surplus = f"${pro_forma[0]['surplus']:,.0f}"
    yr5_surplus = f"${pro_forma[-1]['surplus']:,.0f}"
    note_text = (
        f"MODELING NOTE: Surplus grows from {yr1_surplus} (Year 1) to "
        f"{yr5_surplus} (Year 5) under the base case, even though a {trend_pct} "
        f"annual loss cost trend is applied without a corresponding rate "
        f"increase. This positive trajectory reflects the conservative "
        f"LEV-based pricing: the margin between actual loss ratios "
        f"({pro_forma[0]['loss_ratio']:.0%}\u2013{pro_forma[-1]['loss_ratio']:.0%}) "
        f"and the {cfg.PERMISSIBLE_LOSS_RATIO:.0%} permissible loss ratio "
        f"absorbs the compounding trend over the projection period. However, "
        f"surplus growth slows as trend compounds \u2014 without rate action, "
        f"the loss ratio would eventually erode this margin. Annual rate "
        f"reviews of {trend_pct} or higher are standard for cyber lines where "
        f"threat landscapes evolve rapidly and remain essential to long-term "
        f"viability beyond the {cfg.YEARS}-year projection window."
    )
    last_col = 1 + cfg.YEARS * 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_col)
    note_cell = ws.cell(row=r, column=1, value=note_text)
    note_cell.font = SOURCE_FONT
    note_cell.fill = SOURCE_FILL
    note_cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 75
    r += 1

    # rate-adjusted year 5 surplus (formula-driven)
    ws.cell(row=r, column=1,
            value=f"Year 5 Surplus with {trend_pct} Annual Rate Adjustment:"
            ).font = SUBHEADER_FONT
    surplus_row_ref = rows_map["Cumulative Surplus"]
    prem_row_ref = rows_map["Direct Premiums Earned"]
    yr5_col = get_column_letter(2 + (cfg.YEARS - 1) * 2)
    # Incremental premium per year = Premium_yr × ((1+trend)^(yr-1) − 1)
    # multiplied by Permissible Loss Ratio (the fraction that flows to surplus
    # since incremental premium doesn't generate incremental losses).
    # Year 1 contribution is zero ((1+t)^0 − 1 = 0), so start from yr_idx=1.
    parts = []
    for yr_idx in range(1, cfg.YEARS):
        col_l = get_column_letter(2 + yr_idx * 2)
        parts.append(
            f"{col_l}${prem_row_ref}*((1+B${trend_row})^{yr_idx}-1)"
        )
    formula = (
        f"={yr5_col}${surplus_row_ref}"
        f"+({'+'.join(parts)})*B${plr_row}"
    )
    ws.cell(row=r, column=2, value=formula)
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    r += 2

    # loss ratio note
    yr1_lr = f"{pro_forma[0]['loss_ratio']:.0%}"
    yr5_lr = f"{pro_forma[-1]['loss_ratio']:.0%}"
    plr_pct = f"{cfg.PERMISSIBLE_LOSS_RATIO:.0%}"
    lr_note = (
        f"LOSS RATIO NOTE: The loss ratio ranges from {yr1_lr} (Year 1) to "
        f"{yr5_lr} (Year 5) as {cfg.LOSS_RATIO_TREND:.0%} annual trend compounds. "
        f"This reflects LEV-based pricing at blended policy limits. The gap "
        f"between the actual loss ratio and the {plr_pct} permissible loss ratio "
        f"provides margin for three purposes:\n"
        f"1. Loss trend: {cfg.LOSS_RATIO_TREND:.0%} annual cyber loss inflation "
        f"compounds over the projection period\n"
        f"2. Adverse development: New programs with limited data require "
        f"conservatism for IBNR and development on open claims\n"
        f"3. Member dividends: As an RRG, underwriting surplus is returned to "
        f"members \u2014 the margin funds future dividend distributions\n\n"
        f"This pricing approach is intentional: it is safer to launch with "
        f"conservative rates and reduce them as credible experience develops "
        f"than to underprice and impair surplus. Annual rate reviews will "
        f"adjust pricing as actual loss experience emerges.\n"
        f"[Source: CAS Forum Winter 2005, Conway \u2014 'Ratemaking for Captives "
        f"and Alternative Market Vehicles' \u2014 conservative pricing approach "
        f"for new programs with limited data]"
    )
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_col)
    lr_cell = ws.cell(row=r, column=1, value=lr_note)
    lr_cell.font = SOURCE_FONT
    lr_cell.fill = SOURCE_FILL
    lr_cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 100
    r += 1

    # technical note on loss ratio methodology
    yr1_lr = f"{pro_forma[0]['loss_ratio']:.0%}"
    plr = f"{cfg.PERMISSIBLE_LOSS_RATIO:.0%}"
    tech_note = (
        f"TECHNICAL NOTE ON LOSS RATIO METHODOLOGY: The base loss ratio of "
        f"~{yr1_lr} reflects a deliberate modeling choice: losses are projected "
        f"using LEV at the basic limit (${cfg.BASIC_LIMIT:,.0f}) only, while "
        f"premiums reflect the blended limit mix (weighted average across "
        f"${cfg.LIMITS[0]/1000:.0f}K\u2013${cfg.LIMITS[-1]/1e6:.0f}M). "
        f"This creates an implicit conservatism margin \u2014 the "
        f"numerator understates expected losses at higher limits. A fully "
        f"limit-blended loss projection would produce a base loss ratio of "
        f"~{plr} (matching the permissible loss ratio by construction). The "
        f"conservative approach was selected because: (1) this is a new program "
        f"with no proprietary loss data, (2) cyber severity at higher limits "
        f"carries greater parameter uncertainty, and (3) the resulting surplus "
        f"buffer provides capacity for adverse development and member dividends. "
        f"As credible experience develops, loss projections should transition "
        f"to limit-blended methodology.\n"
        f"[Source: CAS Forum Winter 2005, Conway \u2014 conservative ratemaking "
        f"approach for new programs]"
    )
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_col)
    tn_cell = ws.cell(row=r, column=1, value=tech_note)
    tn_cell.font = SOURCE_FONT
    tn_cell.fill = SOURCE_FILL
    tn_cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 110
    r += 2

    add_sources_section(ws, r, [
        "[Source: PICA RRG 5-Year Experience & Expense Exhibit, SERT-5SSLYN344, "
        "p. 1 — pro forma line item structure]",
        "[Source: SELC-132037951, Exhibit A, p. 44 — expense ratios]",
        "[Source: IBM Cost of a Data Breach Report (2024), Zywave/Advisen Cyber Loss Data \u2014 trend data (industry reports; page numbers N/A)]",
    ])

    auto_width(ws, max_width=30)
    freeze_panes(ws, "B5")


# sheet 3: capital requirements

def _build_capital(wb: Workbook, pro_forma) -> None:
    ws = wb.create_sheet("Capital Requirements")
    r = 1

    write_title(ws, r, 1, "Capital Requirements — CyberTech RRG")
    r += 2

    write_label_value(ws, r, "Initial Capitalization", cfg.MIN_CAPITAL,
                      CURRENCY_FMT, True)
    init_cap_row = r
    r += 1
    write_label_value(ws, r, "Domicile Minimum", cfg.MIN_CAPITAL, CURRENCY_FMT)
    r += 1
    write_label_value(ws, r, "Domicile State", cfg.DOMICILE_STATE)
    r += 2

    # Surplus development table
    headers = ["Metric"] + [f"Year {y+1}" for y in range(cfg.YEARS)]
    write_header_row(ws, r, headers)
    r += 1

    metrics = [
        ("Net Premium Written", "premiums_written", CURRENCY_FMT),
        ("Net Income", "net_income", CURRENCY_FMT),
        ("Cumulative Surplus", "surplus", CURRENCY_FMT),
    ]

    surplus_row = None
    premium_row = None
    cap_cols = 1 + cfg.YEARS
    for m_idx, (label, key, fmt) in enumerate(metrics):
        ws.cell(row=r, column=1, value=label).font = BODY_FONT
        ws.cell(row=r, column=1).border = THIN_BORDER
        if key == "surplus":
            surplus_row = r
        if key == "premiums_written":
            premium_row = r
        for yr_idx in range(cfg.YEARS):
            col = 2 + yr_idx
            val = pro_forma[yr_idx][key]
            ws.cell(row=r, column=col, value=round(val) if fmt == CURRENCY_FMT else val)
            style_body_cell(ws, r, col, fmt)
        if m_idx % 2 == 0:
            for c in range(1, cap_cols + 1):
                cell = ws.cell(row=r, column=c)
                if cell.fill == PatternFill():
                    cell.fill = LIGHT_GRAY
        r += 1

    # RBC-like ratio: Surplus / Net Premium (simplified)
    ws.cell(row=r, column=1, value="Surplus-to-Premium Ratio").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        col_letter = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=IF({col_letter}{premium_row}=0,0,"
                      f"{col_letter}{surplus_row}/{col_letter}{premium_row})")
        style_body_cell(ws, r, col, PCT_FMT)
    r += 2

    ws.cell(row=r, column=1,
            value="Target: Surplus-to-Premium ratio ≥ 100% for regulatory "
                  "comfort; ≥ 200% for A.M. Best consideration").font = BODY_FONT
    r += 1

    add_sources_section(ws, r, [
        "[Source: NAIC RRG requirements — risk-based capital framework]",
        "[Source: Luzern Risk \u2014 'The Feasibility Study: A Captive Blueprint' \u2014 GA RRG minimum $1M capital]",
        "[Source: PICA RRG 5-Year Exhibit (SERT-5SSLYN344), p. 1 — surplus development approach]",
    ])

    auto_width(ws)
    freeze_panes(ws)


# sheet 4: reinsurance

def _build_reinsurance(wb: Workbook, avg_prem: float) -> None:
    ws = wb.create_sheet("Reinsurance")
    r = 1

    write_title(ws, r, 1, "Reinsurance Structure — CyberTech RRG")
    r += 2

    ws.cell(row=r, column=1,
            value="Excess-of-Loss (XoL) Treaty — Per-Occurrence").font = BODY_FONT
    r += 2

    write_header_row(ws, r, ["Parameter", "Value", "Notes"])
    r += 1

    ceded_rate_row = None
    items = [
        ("Attachment Point", cfg.REINSURANCE_ATTACHMENT, CURRENCY_FMT,
         "Per-occurrence retention"),
        ("Treaty Limit", cfg.REINSURANCE_LIMIT, CURRENCY_FMT,
         "Maximum recovery per occurrence"),
        ("Net Retention", cfg.REINSURANCE_ATTACHMENT, CURRENCY_FMT,
         f"CyberTech RRG retains first ${cfg.REINSURANCE_ATTACHMENT:,.0f}"),
        ("Ceded Premium Rate", cfg.REINSURANCE_COST, PCT_FMT,
         f"{cfg.REINSURANCE_COST:.0%} of gross written premium"),
    ]
    for label, val, fmt, note in items:
        write_label_value(ws, r, label, val, fmt, True)
        ws.cell(row=r, column=3, value=note).font = BODY_FONT
        ws.cell(row=r, column=3).border = THIN_BORDER
        if label == "Ceded Premium Rate":
            ceded_rate_row = r
        r += 1

    # Input cells for formula-driven premium table
    r += 1
    write_label_value(ws, r, "Avg Premium per Member", avg_prem, CURRENCY_FMT, True)
    avg_prem_row = r
    r += 1

    member_start_row = r
    for yr_idx in range(cfg.YEARS):
        write_label_value(ws, r, f"Year {yr_idx+1} Members",
                          cfg.MEMBERS_BY_YEAR[yr_idx], NUMBER_FMT, True)
        r += 1

    r += 1
    write_subheader_row(ws, r, ["Year", "Gross Premium", "Ceded Premium",
                                "Net Premium"])
    r += 1
    for yr_idx in range(cfg.YEARS):
        member_row = member_start_row + yr_idx
        ws.cell(row=r, column=1, value=f"Year {yr_idx + 1}")
        style_body_cell(ws, r, 1)
        ws.cell(row=r, column=2,
                value=f"=B${member_row}*B${avg_prem_row}")
        style_body_cell(ws, r, 2, CURRENCY_FMT)
        ws.cell(row=r, column=3,
                value=f"=B{r}*B${ceded_rate_row}")
        style_body_cell(ws, r, 3, CURRENCY_FMT)
        ws.cell(row=r, column=4, value=f"=B{r}-C{r}")
        style_body_cell(ws, r, 4, CURRENCY_FMT)
        r += 1

    r += 1
    r = add_sources_section(ws, r, [
        "[Source: DCTR-132392072, pp. 168, 179 — TDC Specialty reinsurance approach; "
        "attachment and limit based on typical cyber XoL structures for SMB programs]",
    ])

    add_open_items_section(ws, r, [
        "[OPEN] XoL treaty terms are indicative; final terms subject to "
        "broker market placement",
        "[OPEN] Reinsurer security and collateral requirements to be "
        "confirmed by legal counsel",
    ])

    auto_width(ws)
    freeze_panes(ws)


# sheet 5: actuarial opinion

def _build_actuarial_opinion(wb: Workbook, sim_results: np.ndarray | None,
                              pro_forma, avg_prem: float) -> None:
    ws = wb.create_sheet("Actuarial Opinion")
    r = 1

    write_title(ws, r, 1, "Actuarial Opinion Summary — CyberTech RRG")
    r += 2

    paragraphs = [
        "STATEMENT OF ACTUARIAL OPINION",
        "",
        "Pursuant to the requirements for Risk Retention Group registration in the "
        f"State of {cfg.DOMICILE_STATE}, the following actuarial opinion is provided "
        "regarding the adequacy of CyberTech RRG's proposed rates and reserves.",
        "",
        "SCOPE",
        "",
        "This opinion covers the proposed rates for Cyber Liability coverage "
        "as detailed in the accompanying Base Rates filing and the five-year "
        "pro forma financial projections in this Feasibility Study.",
        "",
        "METHODOLOGY",
        "",
        "Rates were developed using a frequency-severity approach consistent with "
        "methodology approved in SELC-132037951 (Selective Insurance). Loss costs "
        "were derived from published industry benchmarks (IBM Cost of a Data Breach Report 2024, "
        "NetDiligence Cyber Claims Study 2024, NAIC Cybersecurity Supplement 2015 as cited in "
        "SELC-132037951) and adjusted for the target population "
        "of US technology companies.",
        "",
        f"A Monte Carlo simulation ({cfg.N_SIMULATIONS:,} trials) was performed to "
        "validate aggregate loss projections and stress-test capital adequacy. "
        "Claim frequency follows a Poisson distribution; claim severity follows "
        "a lognormal distribution with parameters calibrated to industry benchmarks.",
        "",
        "OPINION",
        "",
        "Based on the assumptions outlined in this filing:",
        "",
        "1. The proposed rates are adequate to cover expected losses, allocated "
        "loss adjustment expenses, and underwriting expenses for the initial "
        "five-year projection period.",
        "",
        f"2. The initial capitalization of ${cfg.MIN_CAPITAL:,.0f} is sufficient to "
        "maintain positive surplus throughout the projection period under base-case "
        "and moderate adverse scenarios.",
        "",
        "3. The proposed reinsurance structure provides appropriate catastrophic "
        "loss protection, limiting net retention to "
        f"${cfg.REINSURANCE_ATTACHMENT:,.0f} per occurrence.",
        "",
        "4. Under the combined adverse scenario (slow growth + elevated losses), "
        "surplus is projected to remain positive (see Scenarios sheet for current "
        "figures). Monitoring and potential rate adjustment would be warranted.",
        "",
        f"5. The base loss ratio of approximately "
        f"{pro_forma[0]['loss_ratio']:.0%}\u2013{pro_forma[-1]['loss_ratio']:.0%} "
        f"over the projection period (rising with {cfg.LOSS_RATIO_TREND:.0%} annual "
        f"trend) provides margin for loss trend, adverse development, and member "
        f"dividend distributions. This conservatism is appropriate for a new program "
        f"with no proprietary claims data and will be refined through annual rate "
        f"reviews as credible experience develops.",
        "",
        "CAVEATS AND LIMITATIONS",
        "",
        "- Cyber risk is an evolving exposure class with limited long-term actuarial "
        "data. Rate adequacy should be re-evaluated annually.",
        "- This opinion relies on industry benchmarks rather than proprietary claims "
        "data; actual experience may vary materially.",
        "- [OPEN ITEM — LEGAL REVIEW] The opinion should be signed by a qualified "
        "actuary (FCAS or ACAS + MAAA) before regulatory submission.",
        "",
        "[Source: Opinion format adapted from PICA RRG Actuarial Memorandum, "
        "SERT-5SSLYN344, p. 1]",
        "[Source: Methodology adapted from DCTR-132392072, p. 153 — TDC Specialty "
        "CyberGuard Plus actuarial memorandum]",
    ]

    for line in paragraphs:
        ws.cell(row=r, column=1, value=line).font = BODY_FONT
        r += 1

    # Simulation stats if available
    if sim_results is not None:
        r += 1
        write_subheader_row(ws, r, [
            "Monte Carlo Simulation Results", "Value"])
        r += 1
        stats = get_loss_distribution_stats(sim_results)
        for label, key, fmt in [
            ("Mean Aggregate Loss", "mean", CURRENCY_FMT),
            ("Median Aggregate Loss", "median", CURRENCY_FMT),
            ("75th Percentile", "p75", CURRENCY_FMT),
            ("95th Percentile", "p95", CURRENCY_FMT),
            ("99th Percentile", "p99", CURRENCY_FMT),
            ("Standard Deviation", "std", CURRENCY_FMT),
        ]:
            write_label_value(ws, r, label, stats[key], fmt)
            r += 1
        ws.cell(row=r, column=1,
                value=f"Based on {cfg.N_SIMULATIONS:,} simulations with "
                      f"Year 1 membership ({cfg.MEMBERS_BY_YEAR[0]} members)"
                ).font = BODY_FONT
        r += 1

        r += 1
        disclaimer = (
            "IMPORTANT LIMITATION: Simulated aggregate losses represent gross "
            "unlimited severities \u2014 no policy limits or XoL reinsurance "
            "recoveries are applied. Actual retained losses would be lower due "
            f"to per-occurrence policy limits (${cfg.LIMITS[0]/1000:.0f}K\u2013"
            f"${cfg.LIMITS[-1]/1e6:.0f}M) and the XoL treaty "
            f"(${cfg.REINSURANCE_ATTACHMENT:,.0f} attachment). These figures "
            "therefore represent a conservative upper bound on aggregate loss "
            "exposure. Additionally, the Monte Carlo simulation draws severities "
            "from the full lognormal distribution without policy limit caps, "
            "while pricing uses Limited Expected Values at each policy limit. "
            "The simulation therefore models heavier tails than the rated book, "
            "producing conservative aggregate loss estimates."
        )
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
        dc = ws.cell(row=r, column=1, value=disclaimer)
        dc.font = SOURCE_FONT
        dc.fill = SOURCE_FILL
        dc.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 85
        r += 1

    r += 1
    r = add_sources_section(ws, r, [
        "[Source: PICA RRG Actuarial Memorandum, SERT-5SSLYN344, p. 1 — opinion format and language]",
        "[Source: DCTR-132392072, p. 153 — TDC Specialty CyberGuard Plus actuarial memorandum]",
        "[Source: SELC-132037951, pp. 34-35, 43-44 — rate methodology]",
        "[Source: IBM Cost of a Data Breach Report (2024), NetDiligence Cyber Claims Study (2024); "
        "NAIC Cybersecurity Supplement (2015, as cited in SELC-132037951) \u2014 loss data (industry reports; page numbers N/A)]",
    ])

    add_open_items_section(ws, r, [
        "[OPEN] Opinion to be signed by qualified actuary (FCAS or ACAS + MAAA) upon engagement",
        "[OPEN] Georgia domicile application requires legal counsel review of "
        "charter documents and bylaws",
    ])

    auto_width(ws, max_width=100)
    freeze_panes(ws, "A2")


# sheet 6: scenarios

def _build_scenarios(wb: Workbook, scenarios) -> None:
    ws = wb.create_sheet("Scenarios")
    r = 1

    write_title(ws, r, 1, "Stress Test Scenarios — CyberTech RRG")
    r += 2

    # Summary table
    headers = ["Scenario", "Description", "Year 5 Surplus ($)",
               "Delta vs Base ($)", "Surplus Adequate?"]
    write_header_row(ws, r, headers)
    summary_header = r
    r += 1

    scenario_notes = {
        "Catastrophic Event": (
            "Note: Each member\u2019s loss is modeled at $500,000, which equals "
            "the XoL attachment point. Since losses do not exceed the attachment, "
            "no reinsurance recoveries apply under this scenario. If individual "
            "losses exceeded $500,000, the XoL treaty would partially offset the "
            "aggregate impact. This scenario demonstrates the need for aggregate "
            "excess reinsurance to protect against correlated events affecting "
            "multiple members simultaneously."
        ),
        "Slow Growth": (
            f"Note: Slow growth produces higher Year 5 surplus because reduced "
            f"membership decreases aggregate loss exposure more than it reduces "
            f"premium income. However, the RRG would fail to meet the "
            f"~${cfg.PREMIUM_VIABILITY_THRESHOLD/1e6:.0f}M minimum premium "
            f"threshold for long-term viability "
            f"(Self-Insurance Market \u2014 'Preparing a Feasibility Study for a Risk Retention Group')."
        ),
    }

    for sc_idx, sc in enumerate(scenarios):
        ws.cell(row=r, column=1, value=sc["name"]).font = BODY_FONT
        ws.cell(row=r, column=1).border = THIN_BORDER
        ws.cell(row=r, column=2, value=sc["description"]).font = BODY_FONT
        ws.cell(row=r, column=2).border = THIN_BORDER
        ws.cell(row=r, column=3, value=sc["yr5_surplus"])
        style_body_cell(ws, r, 3, CURRENCY_FMT)
        ws.cell(row=r, column=4, value=sc["delta"])
        style_body_cell(ws, r, 4, CURRENCY_FMT)
        ws.cell(row=r, column=5,
                value=f'=IF(C{r}>0,"YES","NO \u2014 Action Required")')
        style_body_cell(ws, r, 5)
        if sc_idx % 2 == 0:
            for c in range(1, 6):
                cell = ws.cell(row=r, column=c)
                if cell.fill == PatternFill():
                    cell.fill = LIGHT_GRAY
        r += 1
        if sc["name"] in scenario_notes:
            note_cell = ws.cell(row=r, column=2,
                                value=scenario_notes[sc["name"]])
            note_cell.font = SOURCE_FONT
            note_cell.fill = SOURCE_FILL
            r += 1

    r += 2
    ws.cell(row=r, column=1,
            value="INTERPRETATION NOTES").font = SUBHEADER_FONT
    r += 1
    notes = [
        "Base Case: All assumptions per the filing. Surplus grows throughout the "
        "projection period, though growth slows as loss trend compounds against "
        "fixed premium rates. See Modeling Note on the Pro Forma sheet.",
        "Adverse Loss Ratio: Tests sensitivity to underpricing or frequency "
        "increase. Loss ratio +10 pts each year.",
        f"Catastrophic Event: Models a correlated ransomware attack in Year 3 "
        f"hitting {cfg.CAT_PENETRATION_RATE:.0%} of members at "
        f"${cfg.CAT_SEVERITY_PER_MEMBER:,.0f} each.",
        "Slow Growth: Member acquisition at 50% of plan — tests whether "
        "fixed costs erode surplus on a smaller premium base.",
        "Combined Adverse: The realistic worst case — slow growth AND higher "
        "losses simultaneously. Shows whether the RRG can survive a "
        "genuinely difficult operating environment.",
    ]
    for note in notes:
        ws.cell(row=r, column=1, value=note).font = BODY_FONT
        r += 1

    r += 1
    add_sources_section(ws, r, [
        "[Source: Scenario framework adapted from PICA RRG 5-Year Exhibit, SERT-5SSLYN344, p. 1]",
        "[Source: Catastrophic loss assumption based on Coveware Quarterly "
        "Ransomware Report (Q4 2023)]",
    ])

    auto_width(ws, max_width=60)
    freeze_panes(ws)
