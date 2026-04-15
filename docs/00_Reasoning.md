# Reasoning and Judgment Calls

**Prepared by:** William Zhang | April 2026

CyberTech RRG is a member-owned cyber insurer for tech companies, managed by Corgi. It may lose some money on its own initially, but that's okay. The RRG turns Corgi's best customers into member-owners who cross-buy D&O, E&O, and GL, locking in retention, expanding wallet share, and leading to a better financial outcome in the long term. The math checks out, and we should launch it.

## Why does this opportunity exist?

A Risk Retention Group is a member-owned insurance company. Members pool their risk, share in the underwriting results, and operate under a single state charter with federal authority to write in all 50 states.

The cyber insurance market is broken for tech companies. Premiums are up 30-50% since 2021. Coverage terms have tightened. Traditional carriers underwrite a SOC-2 compliant SaaS company and a healthcare data processor using the same framework, which is one bucket for all tech. Low-risk SaaS companies subsidize high-risk data processors. Everyone overpays relative to their actual exposure.

An RRG fixes this. Members pool their own risk separately, benefit from tech-specific underwriting, skip the 20% broker commission, and receive surplus distributions when loss experience is favorable. RRGs aren't profit vehicles on their own. They exist to serve members.

Corgi is uniquely positioned to execute. An existing base of tech startup customers across D&O, E&O, and GL. Platform infrastructure already built. A regulatory relationship with Georgia OCI already established. No other InsurTech has all three.

No publicly available cyber RRG filings exist on SERFF. Feasibility studies go directly to domiciliary state captive divisions. CyberTech RRG would be first to market. The absence of competition validates the gap.

The gap exists. Corgi can fill it. The question is whether there's a legal structure that lets us do it without becoming a traditional carrier.

## Why Georgia?

Georgia is the likely domicile. That's an inference from four signals: Corgi's job posting references "multiple RRGs and captives," implying existing infrastructure; Georgia has an established captive and RRG framework; the GHARRP filing (GHAR-133937924) gave us Georgia-specific regulatory intelligence to build against; also, the $1M minimum capital requirement is standard and achievable.

If Corgi's current RRGs are domiciled elsewhere, the filing adapts with minimal changes. Product design and rate structure are state-agnostic. Only the Georgia-specific [OPEN] items (cancellation notice period, punitive damages, concealment language, other insurance) would need to be swapped for equivalent statutes. Under the Liability Risk Retention Act (15 U.S.C. Section 3901 et seq.), domicile choice matters less than it does for a traditional carrier. A Georgia-domiciled RRG can write cyber liability in all 50 states without separate state licenses.

The filing goes through GA OCI's captive division, not SERFF. Feasibility study, rate filing, and policy forms are submitted directly. The GHARRP filing confirms Georgia actively reviews and provides feedback on RRG submissions.

Georgia's regulatory review flagged several issues that shaped this filing. OCGA 9-9-2 prohibits arbitration in insurance contracts, which is a resolved design decision. Three items remain open: OCGA 33-24-47 may require 45 days cancellation notice, OCGA 51-12-5.1 restricts punitive damages exclusions, and concealment language needs review. Each is documented as [OPEN] in the Policy Forms and referenced in the UW Guidelines. All require legal counsel before filing.

Georgia gives us a domicile and a regulatory path. The next question is what the product actually looks like.

## Why three tiers and not five?

Three risk tiers based on data sensitivity and security posture: Low Risk SaaS, Mid Risk Tech, High Risk Tech. Adapted from Selective's five hazard groups (SELC-132037951, pp. 35, 43) and Vouch/State National's tech classification scheme (STNA-132007333, pp. 2, 136, 204).

Why three instead of five? With 30 Year 1 members, five tiers leaves fewer than six per group. That's not enough credibility to price off of. Three keeps each tier large enough that the experience means something. As membership grows, we subdivide. Starting granular and collapsing tiers later is harder than starting simple and expanding.

Expense load: 20% total underwriting expenses, with 8% commission, 4% other acquisition, 6% general, 2% taxes. Selective's IEE data shows 29.9% (SELC-132037951, Exhibit A, p. 44). We're lower because RRGs have a different cost structure. No traditional broker channel means 8% commission versus 20%. Tech-enabled operations cut general expenses. PICA RRG's 5-Year Exhibit shows countrywide expenses around 24.5% including a broker channel, which supports our 20% target for direct distribution.

Loss assumptions: frequencies of 2.0%-5.0% by tier, adjusted upward from the NAIC Cybersecurity Supplement (2015) baselines of 0.165%-0.330% as cited in SELC-132037951. The adjustment reflects two realities: tech companies face higher cyber exposure than the general commercial population, and the threat landscape has moved significantly since 2015. Severities of $120K-$250K by tier, updated from Selective's $38K average (Kaspersky Lab, 2015) to current benchmarks from IBM's Cost of a Data Breach Report (2024) and the NetDiligence Cyber Claims Study (2024).

Loss costs use Limited Expected Values at the $100K basic limit instead of the full expected value E[X]. This keeps the rate structure internally consistent with the Increased Limits Factor framework. Base premium reflects basic-limit losses. ILFs scale for higher limits. Using E[X] for loss costs would break the ILFs because the base would already include unlimited severity exposure. LEV is the actuarially correct method. Adapted from the methodology in SELC-132037951, Exhibit B, p. 43.

The base loss ratio lands around 30%, well below the 60% permissible. That's deliberate. Losses are projected at basic-limit exposure ($100K). Premiums reflect the blended limit mix ($100K through $5M). A fully limit-blended projection would produce roughly 60%. The conservative approach exists for three reasons: no proprietary claims data yet, greater parameter uncertainty at higher-limit severity, and the surplus buffer funds both adverse development and member dividends. Members aren't being overcharged since as an RRG, surplus is returned to them. That is part of the value proposition.

All-in load factor: 1.667 (permissible loss ratio 60%). Components: 20% UW expenses, 10% management fee, 5% reinsurance, 5% DCCE. The management fee is stated explicitly rather than buried in the expense ratio because it represents Corgi's revenue and should be visible. The CAS Forum Winter 2005 paper supports treating management and fronting fees as a distinct load for captives and alternative market vehicles.

Reinsurance attaches at $500K, $5M limit, excess-of-loss basis. The Monte Carlo simulation (10,000 trials. See 04_Feasibility_Study_v1.xlsx, Actuarial Opinion sheet) puts the 95th percentile individual loss near $645K. A $500K attachment retains the majority of expected losses while ceding the tail. Lower attachment increases ceded premium without materially reducing retained losses. Most claims fall well below $500K. Higher attachment exposes the RRG to individual large losses that could impair surplus. At 30 Year 1 members, one $800K loss wipes out an entire year's net income. The $500K attachment prevents that.

What I'd do differently with more data. Recalibrate frequency and severity by tier using actual policyholder experience instead of industry benchmarks. Transition loss projections from basic-limit to fully limit-blended once there's enough exposure at each limit to be credible. Validate tier boundaries against actual policyholder characteristics to confirm SOC-2 compliance and data sensitivity are the right classification axes. The current model is directionally correct and conservative. The next iteration should be precise.

These design choices produce a product that is actuarially defensible and competitively priced. The question is whether the numbers hold over five years, and whether Corgi can build a business around them.

## Do the numbers work?

The RRG is actuarially sound. Surplus grows from $1.0M to $1.83M over five years. Net income is positive every year: $53K in Year 1, $278K in Year 5. The surplus-to-premium ratio hits 174% by Year 5, clearing the 100% regulatory comfort threshold and approaching the 200% level A.M. Best considers for financial strength ratings.

The feasibility dashboard shows 4 of 5 metrics passing. That one failure is premium volume. $1.05M in Year 5 versus the $5M industry benchmark for long-term viability. I believe this is not a solvency problem, but rather a scale problem. The RRG has more than enough surplus, it just doesn't have enough premium to spread fixed costs efficiently. That's expected for a startup. Corgi's distribution network can compress the timeline.

Loss ratios run 30%-34% over the projection period with 3% annual trend, well below the 60% permissible. That gap exists because losses are modeled at basic-limit exposure by the conservative methodology from Section 3. A fully limit-blended approach would produce roughly 60%.

The stress scenarios tell you where the risks are. Adverse loss ratio (+10 points): surplus falls to $1.53M, which is adequate. Slow growth (50% of planned membership): $1.41M, which is adequate. Both combined: $1.26M, which is still adequate. Then there's the catastrophic scenario: a correlated ransomware event hitting 10% of members at $500K each in Year 3. Surplus goes to negative $3.17M. That one breaks the model.

This is the case for aggregate excess reinsurance. The per-occurrence XoL protects against individual large losses. It does nothing for correlated events hitting multiple members simultaneously. Add aggregate excess with an attachment around $1M.

Loss projections assume ultimate losses with no explicit IBNR reserve. For a new claims-made program, that's defensible in Year 1, since the retroactive date equals inception, so there's no prior period exposure generating late-reported claims. As the book matures and the retroactive date ages, IBNR methodology (chain-ladder or Bornhuetter-Ferguson) becomes necessary. That's a Year 2+ deliverable for the appointed actuary.

So the RRG is actuarially sound. But sound for the RRG and sound for Corgi are two different questions.

## Why this loses money for Corgi (and why that's the right answer)

The financial model (CyberTech_RRG_Financial_Model.xlsx, P&L sheet) shows Corgi losing roughly $3.19M cumulative over five years under the aggressive growth scenario. That number is honest and intentional.

The math is straightforward. Corgi earns $900 per member per year in management and platform fees (15% of $6,003 average premium). Variable cost per member is $680 ($500 operations, $180 claims administration at 3% of premium). That leaves $220 contribution per member. Fixed costs run $150K per year. Breakeven on management fees alone, excluding GTM spend, requires about 681 members. With 175 in Year 5, the RRG doesn't cover its costs as a standalone operation.

Three things justify the investment.

First, lower rates for members. CyberTech's all-in non-loss load is 40% (20% UW expenses, 10% management fee, 5% reinsurance, 5% DCCE). Traditional carriers charge 45-50% (30% UW expenses including 20% broker commission, plus profit, reinsurance, and DCCE). The biggest driver is commission: 8% versus 20%. On top of that, CyberTech has no carrier profit extraction. Surplus goes back to members as dividends. Lower expenses plus surplus return translates to an estimated 25-35% lower effective cost of insurance. Real value that creates real demand.

Second, capital-light recurring fees. Management fees accrue regardless of loss experience. Corgi earns $900 per member per year with no underwriting risk. The RRG bears the risk. Corgi earns the fee. That's the captive management business model.

Third, structural retention through member-ownership. Members who own their insurer don't switch. Switching costs in an RRG are fundamentally different from switching a traditional policy. You're leaving an entity you co-own. Your capital contribution stays behind. Your governance rights vanish. Your dividend history resets. Nobody does that over a 5% rate increase.

Distribution is the clincher. Corgi already has hundreds of tech startup customers buying D&O, E&O, and GL through the platform. The first 30 RRG members aren't cold prospects. They're existing customers being converted. Near-zero incremental CAC on the beachhead cohort. Nobody else can do this because nobody else has Corgi's existing book of tech company relationships.

Every RRG member is a tech company that also needs D&O ($15K average premium), E&O ($10K), and GL ($8K). If Corgi writes those through traditional carriers, the fully loaded LTV per member rises from $3,602 (RRG fees alone) to $11,602 (with cross-sell). At $5,000 steady-state CAC, that's 2.3x LTV/CAC. The $3.19M investment should be evaluated against the lifetime value of 175 multi-product clients, not against management fee revenue in isolation.

The platform play makes this compound. Cyber is RRG number one. Once the infrastructure exists (regulatory framework, technology platform, reinsurance relationships, compliance processes), a D&O RRG launches at a fraction of the cost. Then E&O. Then EPL. Each new RRG deepens the member relationship and adds incremental fee revenue on the same platform. The $1M investment isn't a one-time product launch. It's the foundation of a repeatable model.

This is a proven playbook with clear historical precedents. Marsh, Aon, and Willis Towers Watson all manage captives and RRGs at thin margins on management fees because the real value is the client relationship. Once you manage a company's captive, you manage their entire insurance program. The captive is the anchor product that locks in everything else. RRGs typically take 3-5 years to reach scale. CyberTech's Year 5 premium of $1.05M is below the $5M viability threshold, but Corgi's distribution network can compress the timeline.

The economics work if Corgi can acquire 175 members over five years. That depends entirely on distribution. Well, Corgi's in SF, and it's quite clear that Corgi knows how to distribute.

## Who buys first and why?

Series A-B SaaS companies go first. Fintech and YC alumni come after.

Three reasons for this.

First, demand is structural. These companies need cyber insurance for enterprise sales contracts and SOC-2 compliance. Their customers require it. Their auditors require it. You don't need to educate them on why they need the product. You just need to offer a better version of what they're already buying.

Second, distribution is already built. Corgi has Series A-B SaaS companies on the platform buying D&O, E&O, and GL. The first 30 members are conversions from existing customers, not cold outreach. Near-zero incremental CAC on the beachhead cohort. This is why Corgi and not someone else.

Third, the signal is in the book. Corgi's existing portfolio skews Series A-B SaaS. These companies already trust Corgi with their risk. You go where the relationship capital sits.

Fintech and healthtech are second for a reason. Higher severity profiles (PHI, financial data) mean higher premiums but also higher regulatory complexity (HIPAA, SOX, state-specific rules). Launch with a simpler risk profile. Add complexity after a year of claims data to calibrate against.

YC and accelerator alumni are an acquisition channel instead of a segment. Tight networks amplify referrals, but many of these companies are pre-revenue and won't meet the $500K minimum revenue threshold. Valuable for pipeline. Not the core customer base.

Budget splits 50/50: $500K toward relationship-driven channels (sales team, partnerships) and $500K toward brand-building (content, events, digital). B2B insurance is relationship-driven. The sales team and partnerships close deals. Content and events build the pipeline they close from.

Year 1 blended CAC is $33,333 per closed member. That's $1M divided by 30 closed members (60 pipeline at 50% conversion). This is an investment year. Steady-state CAC drops to $5,000 from Year 2 as organic referrals and Corgi's existing base replace paid acquisition. At $5,000 CAC and $11,602 fully loaded LTV, that's 2.3x LTV/CAC. Not spectacular. But for a product whose job is retention and cross-sell, not standalone profit, it clears the bar.

The distribution plan is realistic because Corgi already has the customers. What remains is the decision to invest.

## Should Corgi launch this?

Launch CyberTech RRG as a strategic platform investment.

Six conditions for launch:

1. Hire an appointed actuary (FCAS/ACAS with MAAA designation) to sign the feasibility study and rate filing. The actuarial opinion cannot be filed without a qualified signing actuary.
2. Engage a reinsurance broker to place the XoL treaty ($500K attachment, $5M limit) and negotiate aggregate excess coverage.
3. File the feasibility study with the GA OCI captive division.
4. Begin member recruitment through Corgi's existing customer base. The first 30 members should come from warm conversion, not cold outreach.
5. Establish an annual rate review cadence. Adjust rates if loss ratio exceeds 50% or membership falls below 80% of plan.
6. Begin planning the D&O RRG as the second product on the platform within 12 months of CyberTech launch.

A note on resourcing. This filing package shows the volume of actuarial work required to stand up a single RRG. Rate development, feasibility analysis, loss modeling, regulatory filings, reinsurance structuring. Now multiply that by every RRG on the platform. The first FCAS actuary hire will focus on high-judgment work: signing actuarial opinions, regulatory relationships, and reserve adequacy. The modeling, filing prep, data pipelines, and rate table generation that produced these workbooks? That's a lot of extra work, we should hire more people.

But FCAS actuaries are expensive. If only there's a student who can build those filings and is looking for a summer internship... :)
