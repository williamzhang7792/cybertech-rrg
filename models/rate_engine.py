"""ILF computation from lognormal LEVs, full rate tables (tier x limit x size)."""

from __future__ import annotations

from typing import Dict, List

import config as cfg
from models.loss_model import compute_loss_cost, _lognormal_params, _lev



def compute_ilf(
    severity_mean: float,
    severity_cv: float,
    limit: float,
    basic_limit: float = cfg.BASIC_LIMIT,
) -> float:
    """LEV(limit) / LEV(basic_limit)."""
    mu, sigma = _lognormal_params(severity_mean, severity_cv)
    return _lev(limit, mu, sigma) / _lev(basic_limit, mu, sigma)


def compute_ilf_table(tier_id: int) -> Dict[int, float]:
    t = cfg.TIERS[tier_id]
    return {
        lim: compute_ilf(t["severity_mean"], t["severity_cv"], lim)
        for lim in cfg.LIMITS
    }


def compute_all_ilf_tables() -> Dict[int, Dict[int, float]]:
    return {tid: compute_ilf_table(tid) for tid in cfg.TIERS}



def ilf_methodology_text() -> List[str]:
    lines = [
        "INCREASED LIMITS FACTOR — METHODOLOGY",
        "",
        "Severity for each risk tier is modeled as a Lognormal distribution.",
        "Parameters are derived from the tier's mean severity (E[X]) and "
        "coefficient of variation (CV):",
        "",
        "    sigma² = ln(1 + CV²)",
        "    mu     = ln(E[X]) − sigma² / 2",
        "",
        "The Limited Expected Value (LEV) at limit L is:",
        "",
        "    LEV(L) = exp(mu + sigma²/2) · Φ((ln L − mu − sigma²) / sigma)"
        "  +  L · [1 − Φ((ln L − mu) / sigma)]",
        "",
        "where Φ is the standard normal CDF.",
        "",
        "The Increased Limits Factor (ILF) for a selected limit relative to "
        f"the basic limit (${cfg.BASIC_LIMIT:,.0f}) is:",
        "",
        f"    ILF(L) = LEV(L) / LEV(${cfg.BASIC_LIMIT:,.0f})",
        "",
        "TIER PARAMETERS:",
    ]
    for tid, t in cfg.TIERS.items():
        mu, sigma = _lognormal_params(t["severity_mean"], t["severity_cv"])
        lines.append(
            f"    Tier {tid} ({t['name']}): "
            f"E[X]=${t['severity_mean']:,.0f}, CV={t['severity_cv']:.1f} "
            f"→ mu={mu:.4f}, sigma={sigma:.4f}"
        )
    lines += [
        "",
        "Values were computed using Python 3 / scipy.stats.norm.cdf and can "
        "be independently verified with the formulas above.",
        "[Source: Methodology adapted from SELC-132037951, Exhibit B, p. 43]",
    ]
    return lines



def compute_base_premium(tier_id: int) -> float:
    """
    Base premium at basic limit using the all-in load factor.

    Premium = Loss Cost / Permissible Loss Ratio
            = Loss Cost × ALL_IN_LOAD_FACTOR

    This ensures that when the pro forma deducts each load component
    (expenses, DCCE, mgmt fee, reinsurance) as a percentage of premium,
    the math balances exactly.
    """
    return compute_loss_cost(tier_id) * cfg.ALL_IN_LOAD_FACTOR


def compute_final_premium(
    tier_id: int,
    limit: int,
    size_factor: float,
    schedule_mod: float = 0.0,
) -> float:
    """
    Final premium = BasePremium × ILF × SizeFactor × (1+ScheduleMod)

    The base premium already incorporates all loading (expenses, DCCE,
    mgmt fee, reinsurance) via the all-in load factor.
    """
    base = compute_base_premium(tier_id)
    ilf = compute_ilf(
        cfg.TIERS[tier_id]["severity_mean"],
        cfg.TIERS[tier_id]["severity_cv"],
        limit,
    )
    return base * ilf * size_factor * (1 + schedule_mod)


def build_rate_table() -> Dict:
    """
    Build the complete rate table structure used by the builders.

    Returns dict with keys:
        base_premiums  — {tier_id: base_premium}
        ilfs           — {tier_id: {limit: ilf}}
        rate_matrix    — list of dicts with tier, limit, size_label,
                         size_factor, final_premium
    """
    base_premiums = {tid: compute_base_premium(tid) for tid in cfg.TIERS}
    ilfs = compute_all_ilf_tables()

    rate_matrix = []
    for tid in cfg.TIERS:
        for lim in cfg.LIMITS:
            for size_label, sf in cfg.SIZE_FACTORS.items():
                rate_matrix.append({
                    "tier_id": tid,
                    "tier_name": cfg.TIERS[tid]["name"],
                    "limit": lim,
                    "size_label": size_label,
                    "size_factor": sf,
                    "final_premium": compute_final_premium(tid, lim, sf),
                })

    return {
        "base_premiums": base_premiums,
        "ilfs": ilfs,
        "rate_matrix": rate_matrix,
    }


def weighted_average_premium() -> float:
    """
    Blended average premium across tier mix and expected limit distribution,
    at base size (1.0) with no schedule modification.
    """
    total = 0.0
    for tid in cfg.TIERS:
        for lim, lim_weight in cfg.EXPECTED_LIMIT_MIX.items():
            total += (
                cfg.TIER_MIX[tid]
                * lim_weight
                * compute_final_premium(tid, lim, 1.0)
            )
    return total
