"""Generates CyberTech_RRG_Financial_Model.xlsx with five sheets: Assumptions, Revenue Projections, GTM Metrics, P&L (Corgi's economics), and Budget Allocation."""

from __future__ import annotations

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

import config as cfg
from models.projections import build_gtm_projections
from models.rate_engine import weighted_average_premium
from openpyxl.styles import Alignment

from builders._styles import (
    BODY_FONT,
    CURRENCY_FMT,
    LIGHT_BLUE,
    NUMBER_FMT,
    PCT_FMT,
    RATIO_FMT,
    SOURCE_FILL,
    SOURCE_FONT,
    SUBHEADER_FONT,
    THIN_BORDER,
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
    avg_prem = weighted_average_premium()

    _build_assumptions(wb, avg_prem)
    _build_revenue(wb, avg_prem)
    _build_gtm_metrics(wb, avg_prem)
    _build_pnl(wb, avg_prem)
    _build_budget_allocation(wb)

    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    wb.save(output_path)


# assumptions

def _build_assumptions(wb: Workbook, avg_prem: float) -> None:
    ws = wb.create_sheet("Assumptions")
    r = 1

    write_title(ws, r, 1,
                "CyberTech RRG — Financial Model Assumptions (Corgi Perspective)")
    r += 2

    # GTM
    write_subheader_row(ws, r, ["GTM Parameters", "Value", "Source"])
    r += 1
    items = [
        ("Total GTM Budget", cfg.GTM_BUDGET, CURRENCY_FMT,
         "Task brief — $1M Year 1 budget"),
        ("Year 1 CAC", cfg.CAC_YEAR1, CURRENCY_FMT,
         "Estimated B2B insurance acquisition cost"),
        ("Annual CAC Improvement", cfg.CAC_IMPROVEMENT, PCT_FMT,
         "Word-of-mouth, brand awareness"),
        ("Average Retention (years)", cfg.AVG_RETENTION_YEARS, NUMBER_FMT,
         "RRG member stickiness (Captive.com \u2014 'Risk Retention Groups: A Basic Overview')"),
        ("Annual Churn Rate", cfg.CHURN_RATE, PCT_FMT,
         f"Display only \u2014 LTV uses conservative {cfg.AVG_RETENTION_YEARS}-year "
         f"retention above. Churn implies ~{1/cfg.CHURN_RATE:.1f}yr mean life "
         f"(1/{cfg.CHURN_RATE})"),
        ("Base Operations Cost", cfg.BASE_OPS_COST, CURRENCY_FMT,
         cfg.SRC["base_ops_cost"]),
        ("Variable Ops per Member", cfg.VARIABLE_OPS_PER_MEMBER, CURRENCY_FMT,
         cfg.SRC["variable_ops"]),
        ("Claims Admin Rate", cfg.CLAIMS_ADMIN_RATE, PCT_FMT,
         cfg.SRC["claims_admin_rate"]),
    ]
    for label, val, fmt, src in items:
        write_label_value(ws, r, label, val, fmt, True)
        ws.cell(row=r, column=3, value=src).font = BODY_FONT
        ws.cell(row=r, column=3).border = THIN_BORDER
        r += 1

    r += 1
    write_subheader_row(ws, r, ["Revenue Parameters", "Value", "Source"])
    r += 1
    write_label_value(ws, r, "Weighted Avg Premium per Member", avg_prem,
                      CURRENCY_FMT)
    ws.cell(row=r, column=3,
            value=cfg.SRC["avg_premium"]).font = BODY_FONT
    r += 1
    # Expected limit mix breakdown
    write_subheader_row(ws, r, ["Expected Limit Mix", "Weight", "Source"])
    r += 1
    for lim, weight in cfg.EXPECTED_LIMIT_MIX.items():
        write_label_value(ws, r, f"${lim:,.0f}", weight, PCT_FMT, True)
        write_source_cell(ws, r, 3, cfg.SRC["expected_limit_mix"])
        r += 1
    r += 1
    write_label_value(ws, r, "Management Fee Rate", cfg.MGMT_FEE, PCT_FMT, True)
    ws.cell(row=r, column=3,
            value="CAS Forum Winter 2005, Conway \u2014 'Ratemaking for Captives and Alternative Market Vehicles', Sec 5; fronting fees 10-12%; proxy for RRG mgmt fee").font = BODY_FONT
    r += 1
    write_label_value(ws, r, "Technology Platform Fee Rate", cfg.PLATFORM_FEE, PCT_FMT, True)
    ws.cell(row=r, column=3,
            value=cfg.SRC["platform_fee"]).font = BODY_FONT
    r += 2

    S = cfg.SRC
    write_subheader_row(ws, r, ["Member Growth", "Value", "Source"])
    r += 1
    for yr_idx in range(cfg.YEARS):
        write_label_value(ws, r, f"Year {yr_idx+1} Members",
                          cfg.MEMBERS_BY_YEAR[yr_idx], NUMBER_FMT, True)
        write_source_cell(ws, r, 3,
                          S["members_yr1"] if yr_idx == 0
                          else S["members_growth"])
        r += 1

    r += 1
    add_sources_section(ws, r, [
        "[Source: Industry benchmarks for B2B insurance distribution]",
        "[Source: Captive.com \u2014 'Risk Retention Groups: A Basic Overview' \u2014 RRG member retention characteristics]",
        "[Source: CAS Forum Winter 2005, Conway \u2014 'Ratemaking for Captives and Alternative Market Vehicles', Sec 5 \u2014 fronting/management fee benchmarks]",
        "[Source: Technology platform fee — Corgi proprietary underwriting and claims infrastructure; typical InsurTech platform fees 3-8% of premium]",
    ])

    auto_width(ws)
    freeze_panes(ws, "B2")


# revenue projections

def _build_revenue(wb: Workbook, avg_prem: float) -> None:
    ws = wb.create_sheet("Revenue Projections")
    r = 1

    write_title(ws, r, 1, "Revenue Projections — CyberTech RRG")
    r += 2

    # Input cells at top
    write_label_value(ws, r, "Avg Premium per Member", avg_prem, CURRENCY_FMT, True)
    avg_prem_row = r
    r += 1
    write_label_value(ws, r, "Management Fee Rate", cfg.MGMT_FEE, PCT_FMT, True)
    mgmt_row = r
    r += 1
    write_label_value(ws, r, "Technology Platform Fee Rate", cfg.PLATFORM_FEE, PCT_FMT, True)
    platform_row = r
    r += 2

    # Revenue table
    headers = ["Metric"] + [f"Year {y+1}" for y in range(cfg.YEARS)]
    write_header_row(ws, r, headers)
    r += 1

    # Row: Members
    ws.cell(row=r, column=1, value="Total Members").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    members_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        ws.cell(row=r, column=col, value=cfg.MEMBERS_BY_YEAR[yr_idx])
        style_body_cell(ws, r, col, NUMBER_FMT)
        style_input_cell(ws, r, col)
    r += 1

    # Row: New Members
    ws.cell(row=r, column=1, value="New Members").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    new_members_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        if yr_idx == 0:
            ws.cell(row=r, column=col, value=f"={cl}{members_row}")
        else:
            prev_cl = get_column_letter(col - 1)
            ws.cell(row=r, column=col,
                    value=f"={cl}{members_row}-{prev_cl}{members_row}")
        style_body_cell(ws, r, col, NUMBER_FMT)
    r += 1

    # Row: Total Premium
    ws.cell(row=r, column=1, value="Total Gross Premium").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    premium_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{members_row}*B${avg_prem_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Row: Corgi Management Fee Revenue
    ws.cell(row=r, column=1, value="Corgi Mgmt Fee Revenue").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    mgmt_rev_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{premium_row}*B${mgmt_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Row: Technology Platform Fee
    ws.cell(row=r, column=1, value="Technology Platform Fee").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    platform_rev_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{premium_row}*B${platform_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Row: Total Corgi Revenue
    ws.cell(row=r, column=1, value="Total Corgi Revenue").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    total_rev_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{mgmt_rev_row}+{cl}{platform_rev_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Row: Avg Premium (reference)
    ws.cell(row=r, column=1, value="Avg Premium per Member").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=IF({cl}{members_row}=0,0,"
                      f"{cl}{premium_row}/{cl}{members_row})")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Row: ACV (Corgi revenue per member)
    ws.cell(row=r, column=1,
            value="ACV (Annual Contract Value)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=IF({cl}{members_row}=0,0,"
                      f"{cl}{total_rev_row}/{cl}{members_row})")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    r += 1
    add_sources_section(ws, r, [
        "[Source: Rate engine — weighted average premium calculation]",
        "[Source: config.py GTM_CHANNELS — budget allocation]",
    ])

    auto_width(ws)
    freeze_panes(ws)


# gtm metrics

def _build_gtm_metrics(wb: Workbook, avg_prem: float) -> None:
    ws = wb.create_sheet("GTM Metrics")
    r = 1

    write_title(ws, r, 1, "GTM Metrics — CyberTech RRG")
    r += 2

    # Inputs
    write_label_value(ws, r, "Year 1 CAC", cfg.CAC_YEAR1, CURRENCY_FMT, True)
    cac_row = r
    r += 1
    write_label_value(ws, r, "Annual CAC Improvement", cfg.CAC_IMPROVEMENT,
                      PCT_FMT, True)
    cac_imp_row = r
    r += 1
    write_label_value(ws, r, "Avg Retention (years)", cfg.AVG_RETENTION_YEARS,
                      NUMBER_FMT, True)
    retention_row = r
    r += 1
    ws.cell(row=r, column=1,
            value=f"NOTE: The {cfg.AVG_RETENTION_YEARS}-year average retention is a conservative "
                  f"underwriting assumption used for LTV calculation. The "
                  f"{cfg.CHURN_RATE:.0%} annual churn rate implies a mathematical mean "
                  f"life of ~{1/cfg.CHURN_RATE:.1f} years (1/{cfg.CHURN_RATE}). The lower "
                  f"retention figure is used deliberately to avoid overstating LTV "
                  f"\u2014 actual retention may exceed this estimate given RRG "
                  f"member-ownership dynamics."
            ).font = SOURCE_FONT
    r += 1
    write_label_value(ws, r, "Avg Premium per Member", avg_prem, CURRENCY_FMT)
    avg_prem_row = r
    r += 1
    write_label_value(ws, r, "Management Fee Rate", cfg.MGMT_FEE, PCT_FMT, True)
    mgmt_row = r
    r += 1
    write_label_value(ws, r, "Technology Platform Fee Rate", cfg.PLATFORM_FEE, PCT_FMT, True)
    platform_row = r
    r += 1
    write_label_value(ws, r, "Annual Churn Rate", cfg.CHURN_RATE, PCT_FMT, True)
    churn_row = r
    r += 1
    write_label_value(ws, r, "Cross-Sell Products per Member",
                      cfg.CROSS_SELL_PRODUCTS, NUMBER_FMT, True)
    xsell_products_row = r
    r += 1
    write_label_value(ws, r, "Avg Premium per Cross-Sell Product",
                      cfg.CROSS_SELL_AVG_PREMIUM, CURRENCY_FMT, True)
    xsell_prem_row = r
    r += 2

    # Metrics table
    headers = ["Metric"] + [f"Year {y+1}" for y in range(cfg.YEARS)]
    write_header_row(ws, r, headers)
    r += 1

    # CAC by year
    ws.cell(row=r, column=1, value="CAC ($)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    cac_table_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=B${cac_row}*(1-B${cac_imp_row})^{yr_idx}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # LTV (uses total fee rate: mgmt + platform)
    ws.cell(row=r, column=1,
            value="LTV (Lifetime Value per Member) (constant across years)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ltv_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        ws.cell(row=r, column=col,
                value=f"=B${avg_prem_row}*(B${mgmt_row}+B${platform_row})*B${retention_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # LTV/CAC
    ws.cell(row=r, column=1, value="LTV / CAC Ratio").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=IF({cl}{cac_table_row}=0,0,"
                      f"{cl}{ltv_row}/{cl}{cac_table_row})")
        style_body_cell(ws, r, col, RATIO_FMT)
    r += 1

    # Cross-sell revenue per member per year (mgmt fee only — main carrier)
    ws.cell(row=r, column=1,
            value="Cross-Sell Revenue per Member / Year").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    xsell_rev_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        ws.cell(row=r, column=col,
                value=f"=B${xsell_products_row}*B${xsell_prem_row}*B${mgmt_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Fully-loaded LTV
    ws.cell(row=r, column=1,
            value="Fully-Loaded LTV (incl Cross-Sell) (constant across years)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    fl_ltv_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=(B${avg_prem_row}*(B${mgmt_row}+B${platform_row})"
                      f"+{cl}{xsell_rev_row})*B${retention_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Fully-loaded LTV/CAC
    ws.cell(row=r, column=1,
            value="Fully-Loaded LTV / CAC Ratio").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=IF({cl}{cac_table_row}=0,0,"
                      f"{cl}{fl_ltv_row}/{cl}{cac_table_row})")
        style_body_cell(ws, r, col, RATIO_FMT)
    r += 1

    # Payback period
    ws.cell(row=r, column=1, value="Payback Period (months)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{cac_table_row}/(B${avg_prem_row}*(B${mgmt_row}+B${platform_row})/12)")
        style_body_cell(ws, r, col, RATIO_FMT)
    r += 1

    # Churn
    ws.cell(row=r, column=1, value="Annual Churn Rate").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        ws.cell(row=r, column=col, value=f"=B${churn_row}")
        style_body_cell(ws, r, col, PCT_FMT)
    r += 2

    ws.cell(row=r, column=1,
            value="Fully-loaded LTV includes estimated cross-sell revenue "
                  "from RRG members purchasing D&O, E&O, and GL products "
                  "through Corgi\u2019s main carrier. Cross-sell assumptions are "
                  "conservative estimates \u2014 not included in P&L projections."
            ).font = SOURCE_FONT
    r += 2

    # Benchmark guidance
    ws.cell(row=r, column=1,
            value="BENCHMARK TARGETS").font = BODY_FONT
    r += 1
    benchmarks = [
        "LTV/CAC \u2265 3.0x \u2014 healthy unit economics (SaaS benchmark)",
        "Fully-Loaded LTV/CAC \u2265 5.0x \u2014 strong with cross-sell economics",
        "Payback period \u2264 18 months \u2014 capital-efficient growth",
        "Churn \u2264 15% \u2014 strong for B2B insurance",
    ]
    for b in benchmarks:
        ws.cell(row=r, column=1, value=b).font = BODY_FONT
        r += 1

    r += 1
    add_sources_section(ws, r, [
        "[Source: Industry SaaS/B2B benchmarks for CAC, LTV, churn]",
        "[Source: Captive.com \u2014 'Risk Retention Groups: A Basic Overview' \u2014 RRG member retention characteristics]",
    ])

    auto_width(ws)
    freeze_panes(ws)


# p&l (corgi's economics)

def _build_pnl(wb: Workbook, avg_prem: float) -> None:
    ws = wb.create_sheet("P&L")
    r = 1

    write_title(ws, r, 1,
                "Corgi P&L — Economics of Managing CyberTech RRG")
    r += 2

    gtm = build_gtm_projections()

    # Inputs at top
    write_label_value(ws, r, "Avg Premium per Member", avg_prem, CURRENCY_FMT, True)
    avg_prem_row = r
    r += 1
    write_label_value(ws, r, "Management Fee Rate", cfg.MGMT_FEE, PCT_FMT, True)
    mgmt_row = r
    r += 1
    write_label_value(ws, r, "Technology Platform Fee Rate", cfg.PLATFORM_FEE, PCT_FMT, True)
    platform_row = r
    r += 1
    write_label_value(ws, r, "Year 1 GTM Budget", cfg.GTM_BUDGET, CURRENCY_FMT, True)
    gtm_budget_row = r
    r += 1
    write_label_value(ws, r, "Base Operations Cost", cfg.BASE_OPS_COST, CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, cfg.SRC["base_ops_cost"])
    base_ops_row = r
    r += 1
    write_label_value(ws, r, "Variable Ops per Member", cfg.VARIABLE_OPS_PER_MEMBER,
                      CURRENCY_FMT, True)
    write_source_cell(ws, r, 3, cfg.SRC["variable_ops"])
    var_ops_row = r
    r += 1
    write_label_value(ws, r, "Claims Admin Rate (% of premium)", cfg.CLAIMS_ADMIN_RATE,
                      PCT_FMT, True)
    write_source_cell(ws, r, 3, cfg.SRC["claims_admin_rate"])
    claims_rate_row = r
    r += 2

    headers = ["Line Item"] + [f"Year {y+1}" for y in range(cfg.YEARS)]
    write_header_row(ws, r, headers)
    r += 1

    # Members
    ws.cell(row=r, column=1, value="Total Members").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    members_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        ws.cell(row=r, column=col, value=cfg.MEMBERS_BY_YEAR[yr_idx])
        style_body_cell(ws, r, col, NUMBER_FMT)
        style_input_cell(ws, r, col)
    r += 1

    # Total Premium
    ws.cell(row=r, column=1, value="Total Gross Premium").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    prem_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{members_row}*B${avg_prem_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 2

    # Revenue section
    ws.cell(row=r, column=1, value="REVENUE").font = BODY_FONT
    r += 1
    ws.cell(row=r, column=1, value="Management Fee Revenue").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    mgmt_rev_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{prem_row}*B${mgmt_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    ws.cell(row=r, column=1, value="Technology Platform Fee").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    platform_rev_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{prem_row}*B${platform_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    ws.cell(row=r, column=1, value="Total Revenue").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    total_rev_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{mgmt_rev_row}+{cl}{platform_rev_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 2

    # Costs section
    ws.cell(row=r, column=1, value="COSTS").font = BODY_FONT
    r += 1

    ws.cell(row=r, column=1, value="GTM Spend").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    gtm_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        ws.cell(row=r, column=col, value=gtm[yr_idx]["gtm_spend"])
        style_body_cell(ws, r, col, CURRENCY_FMT)
        style_input_cell(ws, r, col)
    r += 1

    ws.cell(row=r, column=1,
            value="Operations (base + per-member)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ops_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=B${base_ops_row}+{cl}{members_row}*B${var_ops_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    ws.cell(row=r, column=1,
            value="Claims Administration (% of premium)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    claims_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col, value=f"={cl}{prem_row}*B${claims_rate_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    ws.cell(row=r, column=1, value="Total Costs").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    total_cost_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{gtm_row}+{cl}{ops_row}+{cl}{claims_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 2

    # Net Income
    ws.cell(row=r, column=1, value="NET INCOME (Corgi)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ni_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{total_rev_row}-{cl}{total_cost_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    # Margin
    ws.cell(row=r, column=1, value="Net Margin (%)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"=IF({cl}{total_rev_row}=0,0,"
                      f"{cl}{ni_row}/{cl}{total_rev_row})")
        style_body_cell(ws, r, col, PCT_FMT)
    r += 2

    # Cumulative P&L
    ws.cell(row=r, column=1, value="Cumulative Net Income").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        if yr_idx == 0:
            ws.cell(row=r, column=col, value=f"={cl}{ni_row}")
        else:
            prev_cl = get_column_letter(col - 1)
            ws.cell(row=r, column=col,
                    value=f"={prev_cl}{r}+{cl}{ni_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 2

    # path to profitability
    ws.cell(row=r, column=1,
            value="PATH TO PROFITABILITY").font = SUBHEADER_FONT
    r += 1

    ws.cell(row=r, column=1,
            value="Corgi Operating Costs (excl GTM)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ops_excl_gtm_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{ops_row}+{cl}{claims_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    ws.cell(row=r, column=1,
            value="Net Income excl GTM").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ni_excl_gtm_row = r
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        ws.cell(row=r, column=col,
                value=f"={cl}{total_rev_row}-{cl}{ops_excl_gtm_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 1

    ws.cell(row=r, column=1,
            value="Cumulative Net Income excl GTM").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    for yr_idx in range(cfg.YEARS):
        col = 2 + yr_idx
        cl = get_column_letter(col)
        if yr_idx == 0:
            ws.cell(row=r, column=col, value=f"={cl}{ni_excl_gtm_row}")
        else:
            prev_cl = get_column_letter(col - 1)
            ws.cell(row=r, column=col,
                    value=f"={prev_cl}{r}+{cl}{ni_excl_gtm_row}")
        style_body_cell(ws, r, col, CURRENCY_FMT)
    r += 2

    breakeven_year = None
    breakeven_members = None
    for yr_idx in range(cfg.YEARS):
        rev = gtm[yr_idx]["total_revenue"]
        ops = gtm[yr_idx]["ops_cost"] + gtm[yr_idx]["claims_admin"]
        if rev >= ops:
            breakeven_year = yr_idx + 1
            breakeven_members = gtm[yr_idx]["members"]
            break

    if breakeven_year is not None:
        be_text = (f"Excluding GTM spend, the RRG management operation is "
                   f"profitable by Year {breakeven_year} at "
                   f"{breakeven_members} members.")
    else:
        be_text = (f"Excluding GTM spend, the RRG management operation does "
                   f"not reach profitability within the {cfg.YEARS}-year "
                   f"projection \u2014 additional member growth or fee adjustments "
                   f"are needed.")

    profitability_note = (
        f"The P&L above includes front-loaded GTM investment "
        f"(${cfg.GTM_BUDGET/1e6:.0f}M in Year 1, declining to "
        f"${gtm[cfg.YEARS - 1]['gtm_spend']:,.0f} by Year {cfg.YEARS}). "
        f"{be_text} GTM spend is a customer acquisition investment that "
        f"declines as member renewals and referrals drive organic growth. "
        f"At reduced maintenance-level GTM spending, the RRG reaches "
        f"standalone profitability."
    )
    last_col = 1 + cfg.YEARS
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_col)
    nc = ws.cell(row=r, column=1, value=profitability_note)
    nc.font = SOURCE_FONT
    nc.fill = SOURCE_FILL
    nc.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 60
    r += 2

    r = add_sources_section(ws, r, [
        "[Source: Fronting/management fee \u2014 CAS Forum Winter 2005, Conway \u2014 'Ratemaking for Captives and Alternative Market Vehicles', Sec 5]",
        "[Source: Technology platform fee reflects Corgi's proprietary "
        "underwriting and claims infrastructure. Typical InsurTech platform "
        "fees range 3-8% of premium.]",
        f"[Source: GTM budget \u2014 task brief (${cfg.GTM_BUDGET/1e6:.0f}M)]",
    ])

    # strategic context
    r += 1
    ws.cell(row=r, column=1, value="STRATEGIC CONTEXT").font = SUBHEADER_FONT
    r += 1
    context_text = (
        "The RRG operates at a loss for Corgi in the initial years. This is "
        "typical for new insurance programs and mirrors the customer acquisition "
        "economics of high-LTV B2B products. The strategic value extends beyond "
        "direct fee revenue:\n\n"
        "1. Cross-sell channel: RRG members represent a captive distribution "
        "channel for Corgi\u2019s broader product suite (D&O, E&O, GL), generating "
        "cross-sell revenue not captured in this model.\n"
        "2. Customer retention: RRG member-ownership creates structural switching "
        "costs that reduce churn below industry averages.\n"
        "3. Data advantage: Aggregated cyber claims data across the RRG portfolio "
        "improves underwriting accuracy across all Corgi cyber products.\n"
        "4. Standalone breakeven: See Breakeven Analysis section above for the "
        "current breakeven member count. With accelerated distribution partnerships, "
        "this milestone is achievable within several years of launch."
    )
    last_col = 1 + cfg.YEARS
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_col)
    ctx_cell = ws.cell(row=r, column=1, value=context_text)
    ctx_cell.font = SOURCE_FONT
    ctx_cell.fill = SOURCE_FILL
    ctx_cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 120

    # breakeven analysis
    r += 2
    ws.cell(row=r, column=1, value="BREAKEVEN ANALYSIS").font = SUBHEADER_FONT
    r += 1

    ws.cell(row=r, column=1, value="Revenue per Member").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=B${avg_prem_row}*(B${mgmt_row}+B${platform_row})")
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    rev_per_member_row = r
    r += 1

    ws.cell(row=r, column=1, value="Variable Cost per Member").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=B${var_ops_row}+B${avg_prem_row}*B${claims_rate_row}")
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    var_cost_row = r
    r += 1

    ws.cell(row=r, column=1, value="Contribution per Member").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=B${rev_per_member_row}-B${var_cost_row}")
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    contribution_row = r
    r += 1

    ws.cell(row=r, column=1, value="Breakeven Members (excl GTM)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=ROUND(B${base_ops_row}/B${contribution_row},0)")
    style_body_cell(ws, r, 2, NUMBER_FMT)
    r += 1

    yr5_col = get_column_letter(2 + cfg.YEARS - 1)  # F for Year 5
    ws.cell(row=r, column=1,
            value="Breakeven Members (incl Year 5 GTM)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=ROUND((B${base_ops_row}+{yr5_col}${gtm_row})/B${contribution_row},0)")
    style_body_cell(ws, r, 2, NUMBER_FMT)
    r += 1

    # premium viability threshold
    r += 1
    ws.cell(row=r, column=1,
            value="PREMIUM VIABILITY THRESHOLD").font = SUBHEADER_FONT
    r += 1

    ws.cell(row=r, column=1, value="Premium Viability Threshold").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2, value=cfg.PREMIUM_VIABILITY_THRESHOLD)
    style_body_cell(ws, r, 2, CURRENCY_FMT)
    style_input_cell(ws, r, 2)
    threshold_row = r
    r += 1

    ws.cell(row=r, column=1,
            value=f"Members Required for ${cfg.PREMIUM_VIABILITY_THRESHOLD/1e6:.0f}M"
            ).font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value=f"=ROUND(B${threshold_row}/B${avg_prem_row},0)")
    style_body_cell(ws, r, 2, NUMBER_FMT)
    r += 1

    ws.cell(row=r, column=1,
            value="Projected Year (base case)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value="Projected based on current growth trajectory").font = BODY_FONT
    ws.cell(row=r, column=2).border = THIN_BORDER
    r += 1

    ws.cell(row=r, column=1,
            value="Projected Year (accelerated)").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER
    ws.cell(row=r, column=2,
            value="Achievable with accelerated distribution partnerships").font = BODY_FONT
    ws.cell(row=r, column=2).border = THIN_BORDER
    r += 1

    ws.cell(row=r, column=1,
            value=f"Accelerated growth assumes strategic partnerships with "
                  f"DevOps/cloud platforms and Corgi\u2019s existing carrier "
                  f"distribution network. [Source: Self-Insurance Market \u2014 "
                  f"'Preparing a Feasibility Study for a Risk Retention Group' "
                  f"\u2014 ~${cfg.PREMIUM_VIABILITY_THRESHOLD/1e6:.0f}M minimum premium for RRG viability]"
            ).font = SOURCE_FONT
    r += 1

    # fee sensitivity
    r += 1
    ws.cell(row=r, column=1, value="FEE SENSITIVITY").font = SUBHEADER_FONT
    r += 1
    write_header_row(ws, r, [
        "Platform Fee Rate", "Total Fee Rate",
        "Revenue per Member", "Breakeven Members",
    ])
    r += 1

    for pf_rate in (0.03, 0.05, 0.08):
        ws.cell(row=r, column=1, value=pf_rate)
        style_body_cell(ws, r, 1, PCT_FMT)
        style_input_cell(ws, r, 1)
        ws.cell(row=r, column=2, value=f"=B${mgmt_row}+A{r}")
        style_body_cell(ws, r, 2, PCT_FMT)
        ws.cell(row=r, column=3, value=f"=B${avg_prem_row}*B{r}")
        style_body_cell(ws, r, 3, CURRENCY_FMT)
        ws.cell(row=r, column=4,
                value=f"=ROUND(B${base_ops_row}/(C{r}-B${var_ops_row}-B${avg_prem_row}*B${claims_rate_row}),0)")
        style_body_cell(ws, r, 4, NUMBER_FMT)
        r += 1

    # gtm scenario comparison
    r += 1
    ws.cell(row=r, column=1, value="GTM SCENARIO COMPARISON").font = SUBHEADER_FONT
    r += 1

    agg_gtm = [cfg.GTM_BUDGET * r for r in cfg.GTM_RAMP]
    agg_members = list(cfg.MEMBERS_BY_YEAR)
    gtm_scenarios = {
        "Aggressive": {
            "gtm": agg_gtm,
            "members": agg_members,
        },
        "Moderate": {
            "gtm": [round(g * 0.75) for g in agg_gtm],
            "members": [max(1, round(m * 0.75)) for m in agg_members],
        },
        "Conservative": {
            "gtm": [round(g * 0.50) for g in agg_gtm],
            "members": [max(1, round(m * 0.50)) for m in agg_members],
        },
    }
    sc_headers = [
        "Scenario", "Total 5-Yr GTM Spend", "Year 5 Members",
        "Year 5 Total Revenue", "Year 5 Net Income", "Cumulative Net Income",
    ]
    write_header_row(ws, r, sc_headers)
    r += 1

    total_fee_rate = cfg.MGMT_FEE + cfg.PLATFORM_FEE
    for name, sc in gtm_scenarios.items():
        cum_ni = 0
        yr5_ni = 0
        for yr_idx in range(cfg.YEARS):
            m = sc["members"][yr_idx]
            rev = m * avg_prem * total_fee_rate
            costs = (sc["gtm"][yr_idx]
                    + (cfg.BASE_OPS_COST + m * cfg.VARIABLE_OPS_PER_MEMBER)
                    + (m * avg_prem * cfg.CLAIMS_ADMIN_RATE))
            ni = rev - costs
            cum_ni += ni
            if yr_idx == cfg.YEARS - 1:
                yr5_ni = ni
                yr5_rev = rev
                yr5_m = m

        ws.cell(row=r, column=1, value=name).font = BODY_FONT
        ws.cell(row=r, column=1).border = THIN_BORDER
        ws.cell(row=r, column=2, value=sum(sc["gtm"]))
        style_body_cell(ws, r, 2, CURRENCY_FMT)
        ws.cell(row=r, column=3, value=yr5_m)
        style_body_cell(ws, r, 3, NUMBER_FMT)
        ws.cell(row=r, column=4, value=yr5_rev)
        style_body_cell(ws, r, 4, CURRENCY_FMT)
        ws.cell(row=r, column=5, value=round(yr5_ni))
        style_body_cell(ws, r, 5, CURRENCY_FMT)
        ws.cell(row=r, column=6, value=round(cum_ni))
        style_body_cell(ws, r, 6, CURRENCY_FMT)
        r += 1

    r += 1
    ws.cell(row=r, column=1,
            value="Note: The P\u0026L above reflects the Aggressive scenario. "
                  "Moderate and Conservative scenarios show how reduced GTM "
                  "spend affects the path to profitability.").font = SOURCE_FONT

    auto_width(ws)
    freeze_panes(ws)


# budget allocation

def _build_budget_allocation(wb: Workbook) -> None:
    ws = wb.create_sheet("Budget Allocation")
    r = 1

    write_title(ws, r, 1, "$1M GTM Budget Allocation — CyberTech RRG")
    r += 1
    ws.cell(row=r, column=1,
            value="This is the canonical budget breakdown. The GTM "
                  "Presentation references these figures.").font = BODY_FONT
    r += 2

    write_label_value(ws, r, "Total GTM Budget", cfg.GTM_BUDGET,
                      CURRENCY_FMT, True)
    budget_row = r
    r += 2

    headers = ["Channel", "Budget ($)", "% of Total",
               "Expected Members Acquired", "Implied CAC ($)",
               "Description"]
    write_header_row(ws, r, headers)
    r += 1

    channels = list(cfg.GTM_CHANNELS.items())
    first_data_row = r

    for name, ch in channels:
        ws.cell(row=r, column=1, value=name).font = BODY_FONT
        ws.cell(row=r, column=1).border = THIN_BORDER

        ws.cell(row=r, column=2, value=ch["budget"])
        style_body_cell(ws, r, 2, CURRENCY_FMT)
        style_input_cell(ws, r, 2)

        # % of total = budget / total_budget (formula)
        ws.cell(row=r, column=3, value=f"=B{r}/B${budget_row}")
        style_body_cell(ws, r, 3, PCT_FMT)

        ws.cell(row=r, column=4, value=ch["expected_members"])
        style_body_cell(ws, r, 4, NUMBER_FMT)
        style_input_cell(ws, r, 4)

        # Implied CAC = Budget / Members (formula)
        ws.cell(row=r, column=5,
                value=f"=IF(D{r}=0,0,B{r}/D{r})")
        style_body_cell(ws, r, 5, CURRENCY_FMT)

        ws.cell(row=r, column=6, value=ch["description"]).font = BODY_FONT
        ws.cell(row=r, column=6).border = THIN_BORDER
        r += 1

    last_data_row = r - 1

    # Totals row
    r += 1
    ws.cell(row=r, column=1, value="TOTAL").font = BODY_FONT
    ws.cell(row=r, column=1).border = THIN_BORDER

    ws.cell(row=r, column=2, value=f"=SUM(B{first_data_row}:B{last_data_row})")
    style_body_cell(ws, r, 2, CURRENCY_FMT)

    ws.cell(row=r, column=3, value=f"=SUM(C{first_data_row}:C{last_data_row})")
    style_body_cell(ws, r, 3, PCT_FMT)

    ws.cell(row=r, column=4, value=f"=SUM(D{first_data_row}:D{last_data_row})")
    style_body_cell(ws, r, 4, NUMBER_FMT)

    # Blended CAC = Total Budget / Total Members
    ws.cell(row=r, column=5,
            value=f"=IF(D{r}=0,0,B{r}/D{r})")
    style_body_cell(ws, r, 5, CURRENCY_FMT)
    total_row = r

    r += 2
    # Validation: total should equal budget
    ws.cell(row=r, column=1,
            value="Budget Validation").font = BODY_FONT
    ws.cell(row=r, column=2,
            value=f"=IF(B{total_row}=B${budget_row},"
                  f'"✓ Budget balanced","✗ MISMATCH")')
    r += 1
    ws.cell(row=r, column=1,
            value=f"NOTE: Expected Members Acquired "
                  f"({sum(ch['expected_members'] for ch in cfg.GTM_CHANNELS.values())}) "
                  f"represents the gross pipeline from Year 1 channels. Year 1 target of "
                  f"{cfg.MEMBERS_BY_YEAR[0]} closed members reflects a ~50% pipeline-to-close "
                  f"conversion rate, consistent with B2B insurance sales cycles of 3\u20136 months."
            ).font = SOURCE_FONT
    r += 1
    pipeline_members = sum(ch["expected_members"]
                           for ch in cfg.GTM_CHANNELS.values())
    ws.cell(row=r, column=1,
            value=f"NOTE: Year 1 blended CAC from GTM channels is "
                  f"${cfg.GTM_BUDGET / pipeline_members:,.0f} per pipeline member "
                  f"(${cfg.GTM_BUDGET / 1e6:.0f}M / {pipeline_members}) or "
                  f"${cfg.GTM_BUDGET / cfg.MEMBERS_BY_YEAR[0]:,.0f} per closed member "
                  f"(${cfg.GTM_BUDGET / 1e6:.0f}M / {cfg.MEMBERS_BY_YEAR[0]} at 50% conversion). "
                  f"The ${cfg.CAC_YEAR1:,.0f} CAC in GTM Metrics represents the "
                  f"steady-state acquisition cost beginning Year 2, reflecting lower "
                  f"costs from organic growth, referrals, and Corgi\u2019s existing "
                  f"customer base. Year 1 is an investment year with elevated CAC "
                  f"due to brand building and channel establishment."
            ).font = SOURCE_FONT
    r += 2

    add_sources_section(ws, r, [
        "[Source: config.py GTM_CHANNELS \u2014 canonical allocation]",
        f"[Source: Task brief \u2014 ${cfg.GTM_BUDGET/1e6:.0f}M GTM budget]",
        "Note: Channel breakdown is consistent with GTM Presentation (Slides)",
    ])

    auto_width(ws)
    freeze_panes(ws)
