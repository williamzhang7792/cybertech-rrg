"""Five-year pro forma, GTM financial projections, and stress scenarios."""

from __future__ import annotations

from typing import Dict, List

import config as cfg
from models.loss_model import compute_loss_cost
from models.rate_engine import weighted_average_premium



def build_pro_forma() -> List[Dict]:
    """Modeled after PICA 5-Year Experience & Expense Exhibit."""
    avg_prem = weighted_average_premium()
    years = []

    surplus = float(cfg.MIN_CAPITAL)

    base_loss_ratio = sum(
        cfg.TIER_MIX[tid] * compute_loss_cost(tid)
        for tid in cfg.TIERS
    ) / avg_prem

    for yr_idx in range(cfg.YEARS):
        members = cfg.MEMBERS_BY_YEAR[yr_idx]
        trend_factor = (1 + cfg.LOSS_RATIO_TREND) ** yr_idx
        exp_improvement = (1 - cfg.EXPENSE_RATIO_IMPROVEMENT) ** yr_idx

        premiums_earned = members * avg_prem
        premiums_written = premiums_earned

        loss_ratio = round(base_loss_ratio * trend_factor, 10)
        losses_incurred = premiums_earned * loss_ratio

        dcce = premiums_earned * cfg.DCCE_RATIO
        total_loss_lae = losses_incurred + dcce

        commission = premiums_earned * cfg.EXPENSE_COMPONENTS["Commission"] * exp_improvement
        other_acq = premiums_earned * cfg.EXPENSE_COMPONENTS["Other Acquisition"] * exp_improvement
        general = premiums_earned * cfg.EXPENSE_COMPONENTS["General Expenses"] * exp_improvement
        taxes = premiums_earned * cfg.EXPENSE_COMPONENTS["Taxes, Licenses & Fees"] * exp_improvement
        total_expenses = commission + other_acq + general + taxes

        reinsurance_ceded = premiums_earned * cfg.REINSURANCE_COST
        mgmt_fee = premiums_earned * cfg.MGMT_FEE

        net_income = round(
            premiums_earned - total_loss_lae - total_expenses - reinsurance_ceded - mgmt_fee
        )
        surplus = round(surplus + net_income)

        years.append({
            "year": yr_idx + 1,
            "members": members,
            "avg_premium": avg_prem,
            "premiums_earned": premiums_earned,
            "premiums_written": premiums_written,
            "loss_ratio": loss_ratio,
            "losses_incurred": losses_incurred,
            "dcce": dcce,
            "total_loss_lae": total_loss_lae,
            "commission": commission,
            "other_acquisition": other_acq,
            "general_expenses": general,
            "taxes_fees": taxes,
            "total_expenses": total_expenses,
            "reinsurance_ceded": reinsurance_ceded,
            "mgmt_fee": mgmt_fee,
            "net_income": net_income,
            "surplus": surplus,
        })

    return years



def build_stress_scenarios() -> List[Dict]:
    base = build_pro_forma()
    base_yr5_surplus = base[-1]["surplus"]
    avg_prem = weighted_average_premium()
    base_lr = sum(
        cfg.TIER_MIX[tid] * compute_loss_cost(tid)
        for tid in cfg.TIERS
    ) / avg_prem

    scenarios = []

    # base case
    scenarios.append({
        "name": "Base Case",
        "description": "All assumptions as planned",
        "yr5_surplus": base_yr5_surplus,
        "delta": 0,
    })

    def _run_scenario(member_list, lr_adder=0.0, cat_yr=None):
        surplus = float(cfg.MIN_CAPITAL)
        for yr_idx in range(cfg.YEARS):
            members = member_list[yr_idx]
            pe = members * avg_prem
            trend_factor = (1 + cfg.LOSS_RATIO_TREND) ** yr_idx
            exp_improvement = (1 - cfg.EXPENSE_RATIO_IMPROVEMENT) ** yr_idx
            lr = base_lr * trend_factor + lr_adder
            losses = pe * lr
            dcce = pe * cfg.DCCE_RATIO
            cat_loss = 0
            if cat_yr is not None and yr_idx == cat_yr:
                affected = int(members * cfg.CAT_PENETRATION_RATE)
                cat_loss = affected * cfg.CAT_SEVERITY_PER_MEMBER
            expenses = pe * cfg.TOTAL_EXPENSE_RATIO * exp_improvement
            reins = pe * cfg.REINSURANCE_COST
            mgmt = pe * cfg.MGMT_FEE
            ni = round(pe - losses - dcce - cat_loss - expenses - reins - mgmt)
            surplus = round(surplus + ni)
        return surplus

    # adverse loss ratio
    lr_add = cfg.STRESS_LR_ADDER
    yr5 = _run_scenario(cfg.MEMBERS_BY_YEAR, lr_adder=lr_add)
    scenarios.append({
        "name": "Adverse Loss Ratio",
        "description": f"Loss ratio +{lr_add:.0%} each year",
        "yr5_surplus": yr5,
        "delta": yr5 - base_yr5_surplus,
    })

    # catastrophic event
    yr5 = _run_scenario(cfg.MEMBERS_BY_YEAR, cat_yr=cfg.STRESS_CAT_YEAR)
    scenarios.append({
        "name": "Catastrophic Event",
        "description": (
            f"Correlated ransomware event in Year {cfg.STRESS_CAT_YEAR + 1} "
            f"hitting {cfg.CAT_PENETRATION_RATE:.0%} of members "
            f"at ${cfg.CAT_SEVERITY_PER_MEMBER:,.0f} each"
        ),
        "yr5_surplus": yr5,
        "delta": yr5 - base_yr5_surplus,
    })

    # slow growth
    sgf = cfg.STRESS_SLOW_GROWTH_FACTOR
    slow_members = [max(1, int(m * sgf)) for m in cfg.MEMBERS_BY_YEAR]
    yr5 = _run_scenario(slow_members)
    scenarios.append({
        "name": "Slow Growth",
        "description": f"Member acquisition {sgf:.0%} below plan each year",
        "yr5_surplus": yr5,
        "delta": yr5 - base_yr5_surplus,
    })

    # combined adverse
    yr5 = _run_scenario(slow_members, lr_adder=lr_add)
    scenarios.append({
        "name": "Combined Adverse",
        "description": (
            f"Slow growth ({sgf:.0%} below plan) AND loss ratio "
            f"+{lr_add:.0%} \u2014 realistic worst case"
        ),
        "yr5_surplus": yr5,
        "delta": yr5 - base_yr5_surplus,
    })

    return scenarios



def build_gtm_projections() -> List[Dict]:
    avg_prem = weighted_average_premium()
    years = []

    for yr_idx in range(cfg.YEARS):
        members = cfg.MEMBERS_BY_YEAR[yr_idx]
        cac = cfg.CAC_YEAR1 * (1 - cfg.CAC_IMPROVEMENT) ** yr_idx
        total_premium = members * avg_prem
        mgmt_fee_revenue = total_premium * cfg.MGMT_FEE
        platform_fee_revenue = total_premium * cfg.PLATFORM_FEE
        total_revenue = mgmt_fee_revenue + platform_fee_revenue
        ltv = avg_prem * cfg.TOTAL_FEE_RATE * cfg.AVG_RETENTION_YEARS
        ltv_cac = ltv / cac if cac > 0 else 0
        payback_months = (cac / (avg_prem * cfg.TOTAL_FEE_RATE / 12)) if avg_prem > 0 else 0

        new_members = members if yr_idx == 0 else max(0, members - cfg.MEMBERS_BY_YEAR[yr_idx - 1])
        gtm_ramp = cfg.GTM_RAMP
        gtm_spend = cfg.GTM_BUDGET * gtm_ramp[yr_idx]
        ops_cost = cfg.BASE_OPS_COST + members * cfg.VARIABLE_OPS_PER_MEMBER
        claims_admin = total_premium * cfg.CLAIMS_ADMIN_RATE

        net_income = total_revenue - gtm_spend - ops_cost - claims_admin

        years.append({
            "year": yr_idx + 1,
            "members": members,
            "new_members": new_members,
            "avg_premium": avg_prem,
            "total_premium": total_premium,
            "mgmt_fee_revenue": mgmt_fee_revenue,
            "platform_fee_revenue": platform_fee_revenue,
            "total_revenue": total_revenue,
            "cac": cac,
            "ltv": ltv,
            "ltv_cac": ltv_cac,
            "payback_months": payback_months,
            "churn_rate": cfg.CHURN_RATE,
            "gtm_spend": gtm_spend,
            "ops_cost": ops_cost,
            "claims_admin": claims_admin,
            "net_income": net_income,
        })

    return years
