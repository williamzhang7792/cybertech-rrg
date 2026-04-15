#!/usr/bin/env python3
"""Generate all filing workbooks and plots. Run this, everything rebuilds."""

from __future__ import annotations

import os
import time

import config as cfg
from models.loss_model import (
    members_by_tier,
    simulate_aggregate_losses,
    get_loss_distribution_stats,
    plot_loss_distribution,
)
from models.rate_engine import build_rate_table, weighted_average_premium
from models.projections import build_pro_forma, build_stress_scenarios, build_gtm_projections
from builders import base_rates, feasibility, financial_model, research_tracker


ROOT_DIR = os.path.join(os.path.dirname(__file__), "Cyber_RRG_Filing_WilliamZhang")
FILING_DIR = os.path.join(ROOT_DIR, "02_Filing_Draft")
GTM_DIR = os.path.join(ROOT_DIR, "03_GTM")
RESEARCH_DIR = os.path.join(ROOT_DIR, "01_Research")
PLOTS_DIR = os.path.join(os.path.dirname(__file__), "plots")


def main() -> None:
    t0 = time.time()
    os.makedirs(FILING_DIR, exist_ok=True)
    os.makedirs(GTM_DIR, exist_ok=True)
    os.makedirs(RESEARCH_DIR, exist_ok=True)
    os.makedirs(PLOTS_DIR, exist_ok=True)

    # monte carlo
    print("Running Monte Carlo simulation "
          f"({cfg.N_SIMULATIONS:,} trials) …")
    yr1_members = members_by_tier(cfg.MEMBERS_BY_YEAR[0])
    sim_results = simulate_aggregate_losses(yr1_members)
    stats = get_loss_distribution_stats(sim_results)

    print(f"  Mean aggregate loss:  ${stats['mean']:>12,.0f}")
    print(f"  95th percentile:      ${stats['p95']:>12,.0f}")
    print(f"  99th percentile:      ${stats['p99']:>12,.0f}")

    plot_path = os.path.join(PLOTS_DIR, "loss_distribution.png")
    plot_loss_distribution(sim_results, plot_path)
    print(f"  Plot saved → {plot_path}")

    # rate engine
    print("\nBuilding rate tables …")
    rates = build_rate_table()
    avg_prem = weighted_average_premium()
    print(f"  Weighted avg premium (blended limit mix): ${avg_prem:,.0f}")
    print(f"  Rate matrix entries: {len(rates['rate_matrix']):,}")

    # build workbooks
    path_base = os.path.join(FILING_DIR, "02_Base_Rates_v1.xlsx")
    print(f"\nBuilding {os.path.basename(path_base)} …")
    base_rates.build(path_base)
    print(f"  Saved → {path_base}")

    path_feas = os.path.join(FILING_DIR, "04_Feasibility_Study_v1.xlsx")
    print(f"Building {os.path.basename(path_feas)} …")
    feasibility.build(path_feas, sim_results=sim_results)
    print(f"  Saved → {path_feas}")

    path_fin = os.path.join(GTM_DIR, "CyberTech_RRG_Financial_Model.xlsx")
    print(f"Building {os.path.basename(path_fin)} …")
    financial_model.build(path_fin)
    print(f"  Saved → {path_fin}")

    path_tracker = os.path.join(RESEARCH_DIR, "Precedent_Filing_Tracker.xlsx")
    print(f"Building {os.path.basename(path_tracker)} …")
    research_tracker.build(path_tracker)
    print(f"  Saved → {path_tracker}")

    # summary
    elapsed = time.time() - t0
    pro_forma = build_pro_forma()
    scenarios = build_stress_scenarios()
    gtm = build_gtm_projections()

    print(f"\n{'='*60}")
    print("CyberTech RRG — Generation Complete")
    print(f"{'='*60}")
    print(f"  Time elapsed: {elapsed:.1f}s")
    print(f"\n  Pro Forma Year 5:")
    print(f"    Members:        {pro_forma[-1]['members']:>8,}")
    print(f"    Premium:        ${pro_forma[-1]['premiums_earned']:>12,.0f}")
    print(f"    Net Income:     ${pro_forma[-1]['net_income']:>12,.0f}")
    print(f"    Surplus:        ${pro_forma[-1]['surplus']:>12,.0f}")
    print(f"\n  Stress Scenarios (Year 5 Surplus):")
    for sc in scenarios:
        adequate = "✓" if sc["yr5_surplus"] > 0 else "✗"
        print(f"    {adequate} {sc['name']:<25s} ${sc['yr5_surplus']:>12,.0f}"
              f"  (Δ ${sc['delta']:>+12,.0f})")
    print(f"\n  Corgi Year 5 Total Revenue:    ${gtm[-1]['total_revenue']:>12,.0f}")
    print(f"  Corgi Year 5 Net Income:       ${gtm[-1]['net_income']:>12,.0f}")
    print(f"  Year 5 LTV/CAC:                {gtm[-1]['ltv_cac']:>12.1f}x")
    print(f"\n  Files generated:")
    print(f"    {path_tracker}")
    print(f"    {path_base}")
    print(f"    {path_feas}")
    print(f"    {path_fin}")
    print(f"    {plot_path}")


if __name__ == "__main__":
    main()
