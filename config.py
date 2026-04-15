"""All assumptions in one place, cited. No magic numbers anywhere else."""

# risk tiers
# Structure: Adapted from Selective Insurance (SELC-132037951) hazard groups 1-5
# Tech focus: Adapted from Vouch/State National (STNA-132007333) tech classification
# Frequency baseline: Selective used 0.165%-0.330% (NAIC Cybersecurity Supplement, 2015,
#   as cited in SELC-132037951). Adjusted upward for tech companies per publicly reported
#   industry data (IBM Cost of a Data Breach Report 2024, Zywave/Advisen Cyber Loss Data);
#   tech sector incident rates ~2-5x higher.
# Severity baseline: Selective used $38K avg (Kaspersky Lab, 'Damage Control: The Cost of
#   Security Breaches', 2015, as cited in SELC-132037951). Updated via publicly reported
#   industry benchmarks (IBM Cost of a Data Breach Report 2024, NetDiligence Cyber Claims Study 2024):
#   ~$150K-$250K for SMB (<500 emp).
# Severity distribution: Lognormal — same approach as Selective (SELC-132037951,
#   Exhibit B).
TIERS = {
    1: {
        "name": "Low Risk SaaS",
        "description": (
            "SaaS company, <50 employees, SOC-2 compliant, "
            "no health/financial data"
        ),
        "frequency": 0.020,
        "severity_mean": 120_000,
        "severity_cv": 2.0,
    },
    2: {
        "name": "Mid Risk Tech",
        "description": (
            "Tech company, 50-200 employees, some sensitive data, "
            "basic security"
        ),
        "frequency": 0.035,
        "severity_mean": 180_000,
        "severity_cv": 2.5,
    },
    3: {
        "name": "High Risk Tech",
        "description": (
            "Tech company, 200+ employees or handles health/financial/PII "
            "data extensively"
        ),
        "frequency": 0.050,
        "severity_mean": 250_000,
        "severity_cv": 3.0,
    },
}

# tier mix
# Source: Underwriting judgment — majority early-stage SaaS with limited
#   data exposure, consistent with Corgi's existing book composition.
TIER_MIX = {1: 0.50, 2: 0.35, 3: 0.15}

# limits of liability
# Source: Selective (SELC-132037951, Rule 7016.14) — $50K-$5M
# Source: FCCI (FCCS-133154366) — similar limit structure
LIMITS = [100_000, 250_000, 500_000, 1_000_000, 2_000_000, 5_000_000]
BASIC_LIMIT = 100_000  # Selective Rule 7016.14B — base rates at $100K agg

# Source: Expected limit distribution based on underwriting judgment; industry
#   standard for tech company cyber programs. NetDiligence Cyber Claims Study
#   (2024) — typical SMB coverage limits $500K-$1M.
EXPECTED_LIMIT_MIX = {
    100_000: 0.10,
    250_000: 0.25,
    500_000: 0.35,
    1_000_000: 0.20,
    2_000_000: 0.07,
    5_000_000: 0.03,
}

# expense and loading
# Source: Selective (SELC-132037951, Exhibit A) — IEE data: 29.9% total
#   Commission 20.08%, Other Acq 5.84%, General 7.94%, Taxes 1.77%
# Source: PICA RRG 5-Year Exhibit — countrywide expenses ~24.5%
# Adjustment: RRGs have lower commission costs (no traditional broker channel);
#   RRG expense ratios typically 15-25% vs 30%+ for traditional carriers.
EXPENSE_COMPONENTS = {
    "Commission": 0.08,
    "Other Acquisition": 0.04,
    "General Expenses": 0.06,
    "Taxes, Licenses & Fees": 0.02,
}
PROFIT_LOAD = 0.00  # RRGs return surplus to members (Captive.com — 'Risk Retention Groups: A Basic Overview')
TOTAL_EXPENSE_RATIO = sum(EXPENSE_COMPONENTS.values()) + PROFIT_LOAD  # 0.20
EXPENSE_LOAD_FACTOR = 1.0 / (1.0 - TOTAL_EXPENSE_RATIO)  # 1.25 (UW expenses only)

# RRG-specific loads
# Source: CAS Forum Winter 2005, Conway — 'Ratemaking for Captives and Alternative Market Vehicles', Sec 5
#   Fronting fees 10-12% of premium; applied as proxy for RRG management fee.
MGMT_FEE = 0.10  # Corgi's management fee for administering the RRG
# Source: Corgi proprietary underwriting and claims platform; typical InsurTech
#   platform fees range 3-8% of premium.
PLATFORM_FEE = 0.05  # Technology platform fee — Corgi revenue only, not an RRG load
TOTAL_FEE_RATE = MGMT_FEE + PLATFORM_FEE  # 0.15 — total Corgi revenue per premium $
# Source: Typical XoL pricing for cyber programs
REINSURANCE_COST = 0.05  # % of premium ceded for excess-of-loss protection

# all-in load factor
# Standard actuarial approach: Premium = Loss Cost / Permissible Loss Ratio
# All non-loss loads deducted as % of premium must be accounted for here so
# the pro forma (which deducts each as % of final premium) balances.
DCCE_RATIO = 0.05  # Defense & Cost Containment as % of premium
ALL_IN_LOAD_RATIO = round(TOTAL_EXPENSE_RATIO + MGMT_FEE + REINSURANCE_COST + DCCE_RATIO, 10)  # 0.40
PERMISSIBLE_LOSS_RATIO = round(1.0 - ALL_IN_LOAD_RATIO, 10)  # 0.60
ALL_IN_LOAD_FACTOR = 1.0 / PERMISSIBLE_LOSS_RATIO  # 1.6667

# size relativity factors
# Source: Selective (SELC-132037951, Rule 7016.23B) — revenue/expenditure bands
# Source: Vouch/State National (STNA-132007333) — revenue-based classification
SIZE_FACTORS = {
    "Under $1M revenue": 0.60,
    "$1M - $5M revenue": 0.85,
    "$5M - $10M revenue": 1.00,
    "$10M - $25M revenue": 1.40,
    "$25M - $50M revenue": 1.80,
    "$50M+ revenue": 2.50,
}

# schedule rating
# Source: Selective (SELC-132037951, Rule 7016.23E) — +/- 25% max
# Source: PICA RRG Rating Manual, Section I.E.9 — +/- 25% combined max
SCHEDULE_RATING_MAX = 0.25
SCHEDULE_RATING_FACTORS = [
    "Security Posture (SOC-2, MFA, encryption, backups)",
    "Volume of Sensitive Data (PII, PHI, financial records)",
    "Claims History (prior cyber incidents)",
    "Quality of Incident Response Plan",
    "Third-Party Vendor Risk Management",
    "Employee Security Training Program",
]

# member growth
# Source: Self-Insurance Market — 'Preparing a Feasibility Study for a Risk Retention Group'
#   minimum ~$5M premium for RRG viability
# At avg premium ~$15K/member ≈ 30 members minimum for Year 1
MEMBERS_BY_YEAR = [30, 60, 100, 135, 175]
YEARS = 5

# feasibility study
# Source: Luzern Risk — 'The Feasibility Study: A Captive Blueprint' — RRG minimum capital typically $1M
# Source: NAIC RRG requirements — must maintain risk-based capital ratios
MIN_CAPITAL = 1_000_000
REINSURANCE_ATTACHMENT = 500_000   # XoL attaches at $500K per occurrence
REINSURANCE_LIMIT = 5_000_000     # XoL limit $5M
LOSS_RATIO_TREND = 0.03           # 3%/yr (industry benchmark trend data)
EXPENSE_RATIO_IMPROVEMENT = 0.01  # 1%/yr improvement as membership grows

# GTM assumptions
GTM_BUDGET = 1_000_000
CAC_YEAR1 = 5_000
CAC_IMPROVEMENT = 0.15   # 15% annual CAC improvement (word-of-mouth, brand)
AVG_RETENTION_YEARS = 4  # RRG members stickier than traditional (Captive.com — 'Risk Retention Groups: A Basic Overview')
# CHURN_RATE is displayed for benchmarking context but does not drive calculations.
# AVG_RETENTION_YEARS is the primary LTV input — set conservatively below the
# mathematical implied retention of 1/CHURN_RATE ≈ 6.7 years.
CHURN_RATE = 0.15

# Corgi operating costs
BASE_OPS_COST = 150_000          # Fixed annual ops (office, compliance, accounting)
VARIABLE_OPS_PER_MEMBER = 500    # Per-member servicing (UW, policy admin)
CLAIMS_ADMIN_RATE = 0.03         # 3% of premium — third-party claims admin (TPA)

# cross-sell (fully-loaded LTV only, not in P&L)
CROSS_SELL_PRODUCTS = 2              # Additional Corgi products per RRG member (D&O, E&O, GL)
CROSS_SELL_AVG_PREMIUM = 10_000      # Avg premium per cross-sell product

GTM_RAMP = [1.00, 0.60, 0.40, 0.30, 0.25]  # Year-over-year GTM spend as fraction of Year 1
PREMIUM_VIABILITY_THRESHOLD = 5_000_000  # Minimum premium for long-term RRG viability (SIM Feasibility Guide)
CAT_PENETRATION_RATE = 0.10      # Fraction of members affected in catastrophic scenario
CAT_SEVERITY_PER_MEMBER = 500_000  # Loss per affected member in cat scenario

# stress scenario parameters
STRESS_LR_ADDER = 0.10        # Adverse scenario: +10 percentage points on loss ratio
STRESS_SLOW_GROWTH_FACTOR = 0.50  # Slow growth: 50% of planned membership
STRESS_CAT_YEAR = 2           # Catastrophic event occurs in Year 3 (0-indexed)

# GTM channel allocation — canonical source for both the Financial Model
# spreadsheet and the GTM Presentation (Slides).
GTM_CHANNELS = {
    "Content Marketing & Thought Leadership": {
        "budget": 200_000,
        "expected_members": 12,
        "description": "Blog, whitepapers, webinars on cyber risk for tech cos",
    },
    "Partnerships & Integrations": {
        "budget": 250_000,
        "expected_members": 15,
        "description": "API integrations with DevOps/cloud platforms, co-marketing",
    },
    "Events & Conferences": {
        "budget": 150_000,
        "expected_members": 8,
        "description": "RSA, SaaStr, InsurTech Connect sponsorships & booths",
    },
    "Digital Advertising": {
        "budget": 150_000,
        "expected_members": 10,
        "description": "LinkedIn, Google Ads targeting tech CTOs/CFOs",
    },
    "Sales Team": {
        "budget": 250_000,
        "expected_members": 15,
        "description": "2 BDRs + 1 AE focused on outbound to Series A-C startups",
    },
}

# simulation
N_SIMULATIONS = 10_000
RANDOM_SEED = 42

# domicile
# Source: Corgi's actuary posting lists GA OCI; GHARRP filing (GHAR-133937924)
#   shows Georgia approves RRG/risk pool filings.
# Source: Luzern Risk — 'The Feasibility Study: A Captive Blueprint' — Georgia requires $1M minimum capital for RRGs.
DOMICILE_STATE = "Georgia"
DOMICILE_RATIONALE = (
    "Corgi's existing RRG filings are with GA OCI; Georgia has an "
    "established RRG regulatory framework"
)

# assumption sources (for .xlsx per-row citation)
SRC = {
    "tier_frequency": (
        "NAIC Cybersecurity Supplement (2015, as cited in SELC-132037951) baseline 0.165%-0.330%, "
        "adjusted for tech sector (IBM Cost of a Data Breach Report 2024, Zywave/Advisen Cyber Loss Data)"
    ),
    "tier_severity": "IBM Cost of a Data Breach Report (2024), NetDiligence Cyber Claims Study (2024), SMB segment",
    "tier_cv": (
        "Estimated from NetDiligence Cyber Claims Study (2024); "
        "lognormal approach per SELC-132037951, Exhibit B, p. 43"
    ),
    "tier_name": "SELC-132037951, pp. 35, 43 — hazard groups; STNA-132007333, pp. 2, 136, 204 — tech classification",
    "tier_description": "SELC-132037951, pp. 35, 43 — hazard groups; STNA-132007333, pp. 2, 136, 204 — tech classification",
    "tier_mix": "UW judgment — Corgi book composition",
    "basic_limit": "SELC-132037951, Rule 7016.14, p. 25",
    "limit_options": "SELC-132037951, Rule 7016.14, p. 25; FCCS-133154366, pp. 9-13",
    "expense_components": (
        "SELC-132037951, Exhibit A, p. 44 (IEE data), "
        "adjusted for RRG cost structure [modified]"
    ),
    "profit_load": "RRGs return surplus to members (Captive.com \u2014 'Risk Retention Groups: A Basic Overview')",
    "total_expense_ratio": "Sum of expense components above",
    "expense_load_factor": "Calculated: 1 / (1 − UW expense ratio)",
    "mgmt_fee": "CAS Forum Winter 2005, Conway \u2014 'Ratemaking for Captives and Alternative Market Vehicles', Sec 5; fronting fees 10-12%; proxy for RRG mgmt fee",
    "platform_fee": "Corgi proprietary underwriting and claims platform; typical InsurTech platform fees 3-8% of premium",
    "reinsurance_cost": "Typical cyber XoL pricing for SMB programs",
    "dcce_ratio": "Industry standard DCCE allocation",
    "all_in_load_ratio": "Calculated — sum of all non-loss loads",
    "permissible_lr": "Calculated: 1 − all-in load ratio",
    "all_in_load_factor": "Calculated: 1 / permissible loss ratio",
    "expected_limit_mix": (
        "Underwriting judgment; NetDiligence Cyber Claims Study (2024) "
        "\u2014 typical SMB coverage limits $500K\u2013$1M"
    ),
    "size_factors": "SELC-132037951, Rule 7016.23B, pp. 34-35; STNA-132007333, pp. 2, 136, 204",
    "members_yr1": (
        "Self-Insurance Market \u2014 'Preparing a Feasibility Study for a Risk Retention Group' "
        "\u2014 ~$5M min premium for RRG viability"
    ),
    "members_growth": "Projected growth trajectory",
    "min_capital": "Luzern Risk \u2014 'The Feasibility Study: A Captive Blueprint' \u2014 GA RRG minimum $1M",
    "reinsurance_attachment": "Typical cyber XoL structure for SMB programs",
    "reinsurance_limit": "Typical cyber XoL structure for SMB programs",
    "loss_trend": "Industry benchmark trend data — 3-5% annually",
    "expense_improvement": "Industry benchmark — scale economies",
    "domicile": DOMICILE_RATIONALE,
    "avg_premium": "Blended across tier mix \u00d7 expected limit mix (rate engine)",
    "base_loss_ratio": "Calculated — loss cost / premium",
    "gtm_budget": "Task brief — $1M Year 1 budget",
    "cac_yr1": "Estimated B2B insurance acquisition cost",
    "cac_improvement": "Word-of-mouth, brand awareness",
    "retention_years": "RRG member stickiness (Captive.com \u2014 'Risk Retention Groups: A Basic Overview')",
    "churn_rate": "Lower than industry \u2014 member ownership model",
    "base_ops_cost": "Estimated fixed ops (office, compliance, accounting) for RRG manager",
    "variable_ops": "Per-member servicing cost (underwriting, policy admin)",
    "claims_admin_rate": "Third-party claims administration \u2014 typical TPA rate for small programs",
    "stress_lr_adder": "Standard actuarial stress test \u2014 +10 percentage points",
    "stress_slow_growth": "50% of planned membership \u2014 distribution challenges",
    "stress_cat_year": "Catastrophic event in Year 3 \u2014 correlated ransomware scenario",
}
