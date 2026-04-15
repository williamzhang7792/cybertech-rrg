"""Monte Carlo simulation for aggregate cyber losses.
Frequency: Poisson. Severity: Lognormal."""

from __future__ import annotations

import math
from typing import Dict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

import config as cfg



def _lognormal_params(mean: float, cv: float) -> tuple[float, float]:
    sigma2 = math.log(1 + cv ** 2)
    sigma = math.sqrt(sigma2)
    mu = math.log(mean) - sigma2 / 2
    return mu, sigma


def _lev(limit: float, mu: float, sigma: float) -> float:
    """
    Limited Expected Value of a Lognormal(mu, sigma) at *limit*.

    LEV(L) = exp(mu + sigma²/2) · Φ((ln L − mu − sigma²) / sigma)
             + L · (1 − Φ((ln L − mu) / sigma))
    """
    sigma2 = sigma ** 2
    d1 = (math.log(limit) - mu - sigma2) / sigma
    d2 = (math.log(limit) - mu) / sigma
    return (
        math.exp(mu + sigma2 / 2) * norm.cdf(d1)
        + limit * (1 - norm.cdf(d2))
    )



def compute_loss_cost(tier_id: int) -> float:
    """Pure-premium at basic limit using LEV, not raw E[X]."""
    t = cfg.TIERS[tier_id]
    mu, sigma = _lognormal_params(t["severity_mean"], t["severity_cv"])
    lev_basic = _lev(cfg.BASIC_LIMIT, mu, sigma)
    return round(t["frequency"] * lev_basic, 2)



def simulate_aggregate_losses(
    n_members_by_tier: Dict[int, int],
    n_simulations: int = cfg.N_SIMULATIONS,
    seed: int = cfg.RANDOM_SEED,
) -> np.ndarray:
    """
    Simulate aggregate annual losses across all members.

    Returns an array of shape (n_simulations,) with total loss per trial.
    """
    rng = np.random.default_rng(seed)
    results = np.zeros(n_simulations)

    for tier_id, n_members in n_members_by_tier.items():
        if n_members == 0:
            continue
        t = cfg.TIERS[tier_id]
        mu, sigma = _lognormal_params(t["severity_mean"], t["severity_cv"])

        for sim in range(n_simulations):
            # Poisson claim counts for each member in this tier
            counts = rng.poisson(t["frequency"], size=n_members)
            total_claims = int(counts.sum())
            if total_claims > 0:
                severities = rng.lognormal(mu, sigma, size=total_claims)
                results[sim] += severities.sum()

    return results


def get_loss_distribution_stats(results: np.ndarray) -> Dict[str, float]:
    return {
        "mean": float(np.mean(results)),
        "median": float(np.median(results)),
        "p75": float(np.percentile(results, 75)),
        "p95": float(np.percentile(results, 95)),
        "p99": float(np.percentile(results, 99)),
        "std": float(np.std(results)),
    }



def plot_loss_distribution(results: np.ndarray, filepath: str) -> None:
    stats = get_loss_distribution_stats(results)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(results, bins=80, edgecolor="white", alpha=0.85, color="#2563eb")

    for label, key, color, ls in [
        ("Mean", "mean", "#dc2626", "-"),
        ("95th %ile", "p95", "#f59e0b", "--"),
        ("99th %ile", "p99", "#7c3aed", "-."),
    ]:
        ax.axvline(stats[key], color=color, linestyle=ls, linewidth=1.5,
                   label=f"{label}: ${stats[key]:,.0f}")

    ax.set_xlabel("Aggregate Annual Loss ($)")
    ax.set_ylabel(f"Frequency (of {cfg.N_SIMULATIONS:,} simulations)")
    ax.set_title("CyberTech RRG — Simulated Aggregate Loss Distribution")
    ax.legend(loc="upper right")
    ax.xaxis.set_major_formatter(
        matplotlib.ticker.FuncFormatter(lambda x, _: f"${x:,.0f}")
    )
    fig.tight_layout()
    fig.savefig(filepath, dpi=150)
    plt.close(fig)



def members_by_tier(total_members: int) -> Dict[int, int]:
    raw = {tid: int(round(total_members * pct))
           for tid, pct in cfg.TIER_MIX.items()}
    # Adjust rounding so total is exact
    diff = total_members - sum(raw.values())
    if diff != 0:
        largest_tier = max(raw, key=raw.get)
        raw[largest_tier] += diff
    return raw
