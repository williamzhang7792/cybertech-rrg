# CYBERTECH RRG — UNDERWRITING GUIDELINES AND RATING PLAN

**Draft v1**
**CyberTech Risk Retention Group, Inc.**
**Domiciled in the State of Georgia**

---

## I. GENERAL RULES

### A. Insured Classification

[Source: STNA-132007333, pp. 2, 136, 204 — tech company classification; SELC-132037951, pp. 35, 43 — hazard group structure]

All applicants shall be classified into one of three risk tiers based on primary business activity, data sensitivity, employee count, and security posture at the time of application. Classification shall be determined by the underwriter and documented in the insured's file.

**Tier 1 — Low Risk SaaS**
SaaS company, fewer than 50 employees, SOC-2 compliant or equivalent, no health or financial data processed or stored. Examples include developer tools, project management platforms, CRM applications, and internal collaboration software.

**Tier 2 — Mid Risk Tech**
Technology company, 50 to 200 employees, some sensitive data exposure, basic security controls in place. Examples include Series A fintech companies, edtech platforms with student PII, and marketing technology companies with behavioral data.

**Tier 3 — High Risk Tech**
Technology company with more than 200 employees, or any technology company that handles health, financial, or personally identifiable information extensively regardless of employee count. Examples include healthtech companies with PHI, payments processors, and data aggregators.

Classification is based on the insured's operations as of the policy effective date. If an insured's risk profile changes materially during the policy period, the insured must notify CyberTech RRG within 30 days. Reclassification, if warranted, shall take effect at the next renewal. Mid-term reclassification may be applied with the insured's written consent if the change in risk profile is material (e.g., acquisition of a company with PHI or financial data exposure), subject to CUO approval. [modified — adapted from Selective's five hazard groups to three tiers for tech-sector specificity]

### B. Eligibility Criteria

[Source: FCCS-133154366, pp. 9-13; PHLX-131804819, pp. 5-9]

To be eligible for coverage under a CyberTech RRG policy, the applicant must satisfy all of the following requirements:

1. The applicant must be a United States-based technology company.
2. The applicant must be a member of CyberTech RRG (capital contribution required; see Section V).
3. The applicant must have minimum annual revenue of $500,000. This requirement may be waived for seed-stage companies with board approval, subject to underwriting review.
4. The applicant must complete the CyberTech RRG Application, including the security posture questionnaire, in full.
5. The applicant must not appear on the ineligible risks list (see Section I.C).

### C. Ineligible Risks

[Source: FCCS-133154366, pp. 9-13, modified for cyber/tech]

The following classes of risk are ineligible for coverage and shall not be written by CyberTech RRG:

1. Financial institutions, including banks, credit unions, and broker-dealers regulated under federal banking or securities law.
2. Companies primarily engaged in adult content production or distribution, or online gambling.
3. Cryptocurrency exchanges or companies whose primary business is cryptocurrency custody.
4. Defense or military contractors holding classified contracts.
5. Companies with unresolved regulatory enforcement actions related to data privacy or information security at the time of application.

[modified — adapted from FCCI exclusion list; narrowed to technology sector and cyber-relevant risk characteristics]

### D. Policy Term

[Source: PICA RRG Rating Manual, SERT-5SSLYN344, p. 4; SELC-132037951, Rule 7016.19]

All policies shall be issued for a one-year term and renewed annually. Short-term policies shall be written on a pro-rata basis.

All policies are written on a claims-made and reported basis. Coverage applies only to claims first made against the insured and reported to CyberTech RRG during the policy period or any applicable extended reporting period. The retroactive date shall be as stated in the Declarations.

### D-1. Claims-Made Maturity Factors

[Source: PICA RRG Initial Rates, SERT-5SSLYN344 — maturity year pricing]

Because claims-made policies accumulate exposure as the retroactive date ages, the following maturity factors shall apply to the annual premium. The maturity year is determined by the number of consecutive years the insured has maintained claims-made coverage with CyberTech RRG or a prior carrier (with prior acts coverage).


| Maturity Year                          | Factor |
| -------------------------------------- | ------ |
| Year 1 (new policy, retro = inception) | 0.60   |
| Year 2                                 | 0.75   |
| Year 3                                 | 0.90   |
| Year 4 and subsequent                  | 1.00   |


[OPEN — Factors are illustrative; actuarial review required. Cyber claims-made maturity may differ from GL/med-mal due to shorter reporting tails.]

### E. Premium Computation

[Source: SELC-132037951, Rule 7016.22, p. 34; SERT-5SSLYN344, pp. 3-4]

The annual premium for each insured shall be computed as follows. All intermediate results shall be rounded to the nearest dollar at each step (with $0.50 rounded up).

**Step 1. Determine Risk Tier.** Classify the insured per Section I.A. The risk tier determines the base premium.

**Step 2. Look Up Base Premium at Basic Limit.** The base premium at the basic limit ($100,000 per claim/aggregate) is:


| Risk Tier               | Loss Cost | Base Premium |
| ----------------------- | --------- | ------------ |
| Tier 1 — Low Risk SaaS  | $1,148    | $1,913       |
| Tier 2 — Mid Risk Tech  | $2,182    | $3,636       |
| Tier 3 — High Risk Tech | $3,274    | $5,456       |


Base Premium = Loss Cost x All-In Load Factor (1.667). The load factor reflects a 60% permissible loss ratio. Loss costs are Limited Expected Values (LEV) at the $100,000 basic limit, consistent with the ILF framework. See 02_Base_Rates_v1.xlsx, Loss Cost Model sheet for derivation.

**Step 3. Apply Increased Limits Factor (ILF).** Multiply the base premium by the ILF corresponding to the selected policy limit. ILFs are computed as LEV(selected limit) / LEV(basic limit) for each tier. See 02_Base_Rates_v1.xlsx, Increased Limits Factors sheet for the complete table.

**Step 4. Apply Size Relativity Factor.** Multiply by the size factor corresponding to the insured's annual revenue band:


| Revenue Band | Size Factor |
| ------------ | ----------- |
| Under $1M    | 0.60        |
| $1M - $5M    | 0.85        |
| $5M - $10M   | 1.00        |
| $10M - $25M  | 1.40        |
| $25M - $50M  | 1.80        |
| $50M+        | 2.50        |


[Source: SELC-132037951, Rule 7016.23B, pp. 34-35; STNA-132007333, pp. 2, 136, 204]

**Step 5. Apply Premium Discounts.** Apply the applicable discount per Section I.F (New Member, Risk Management Credit, or Multi-Year Commitment). Where multiple discounts apply, the insured shall receive the single greatest discount, not the sum.

**Step 6. Apply Schedule Rating Modification.** Apply the schedule rating credit or debit per Section I.G (maximum +/-25% combined).

**Step 7. Apply Claims-Made Maturity Factor.** Multiply by the maturity factor from Section I.D-1. New policies with retroactive date equal to inception date receive the Year 1 factor of 0.60.

Note: The $6,003 weighted average premium used in the Feasibility Study (04_Feasibility_Study_v1.xlsx) and Financial Model (CyberTech_RRG_Financial_Model.xlsx) assumes mature (Year 4+) policies at a 1.00 maturity factor. Actual Year 1 premiums will be lower due to claims-made maturity factors. This is a conservative assumption for pro forma projections: it overstates Year 1 premium income relative to what will be collected, but avoids embedding maturity step-ups that complicate multi-year surplus projections.

**Step 8. Compare to Minimum Premium.** The final premium shall be the greater of the calculated premium or the applicable minimum premium.

[OPEN — Minimum premiums to be set by board. Recommended: Tier 1 $1,000, Tier 2 $2,000, Tier 3 $3,000, subject to actuarial review.]

See 02_Base_Rates_v1.xlsx, Premium Calculator sheet for a worked example.

### F. Premium Discounts

[Source: PICA RRG Rating Manual, SERT-5SSLYN344, pp. 3-5, modified]

The following discounts may be applied to the computed premium at Step 5 of the premium computation sequence (after size factor, before schedule rating). Where multiple discounts apply, the insured shall receive the single greatest discount, not the sum. This is intentional: the New Member Discount already provides a substantial first-year reduction, and combining it with other credits would push Year 1 premiums below the level needed to fund claims-made exposure as the book matures. The Risk Management Credit and Multi-Year Commitment Discount are designed to reward retention and security investment in renewal years after the New Member Discount expires.

**1. New Member Discount.** First-year premium shall be reduced by 25%. This discount applies only to the first policy year and is not renewable. [modified — PICA offered a four-year step discount (75%/50%/35%/20%); CyberTech offers a single first-year discount given shorter claims maturity for cyber lines and the separate claims-made maturity factor in Section I.D-1]

**2. Risk Management Credit.** A credit of up to 10% of premium shall be available to insureds that maintain SOC-2 Type II certification or complete a CyberTech RRG-approved cybersecurity training program. Documentation must be provided at the time of application or renewal.

**3. Multi-Year Commitment Discount.** A credit of 5% shall be available to insureds that execute a three-year membership agreement with CyberTech RRG.

### G. Schedule Rating

[Source: SELC-132037951, Rule 7016.23E, p. 37; SERT-5SSLYN344, p. 6]

Schedule rating permits the underwriter to apply credits or debits to the manual premium based on individual risk characteristics not fully reflected in the classification system. The combined maximum schedule modification is +/-25%.

The following six factors shall be evaluated. Each factor carries a maximum credit or debit of +/-4.17% (25% divided by 6 factors):


| Factor                                                 | Maximum Credit/Debit |
| ------------------------------------------------------ | -------------------- |
| Security Posture (SOC-2, MFA, encryption, backups)     | +/-4.17%             |
| Volume of Sensitive Data (PII, PHI, financial records) | +/-4.17%             |
| Claims History (prior cyber incidents)                 | +/-4.17%             |
| Quality of Incident Response Plan                      | +/-4.17%             |
| Third-Party Vendor Risk Management                     | +/-4.17%             |
| Employee Security Training Program                     | +/-4.17%             |


Schedule rating credits or debits exceeding 10% in aggregate require approval of the Chief Underwriting Officer. All schedule modifications must be documented in the insured's underwriting file with written justification for each factor.

### H. Coverage Change Requests

[Source: SERT-5SSLYN344, pp. 5-6]

Requests for changes to coverage, limits, or retention during the policy period must be submitted in writing by an authorized representative of the member insured.

The premium and rules in effect on the effective date of the change shall apply. Premium adjustments for mid-term changes shall be calculated on a pro-rata basis for the remaining portion of the policy period.

### I. Return Premium and Cancellation

[Source: SERT-5SSLYN344, pp. 6-7; GHAR-133937924, Objection #7]

**Cancellation by CyberTech RRG.** CyberTech RRG may cancel a policy by providing written notice to the member insured. Return premium shall be calculated on a pro-rata basis. [OPEN — Georgia may require 45 days advance written notice per OCGA 33-24-47. Final notice period subject to legal review.]

**Cancellation by Member Insured.** A member insured may cancel a policy by submitting a written request. Return premium shall be calculated on a short-rate basis.

**Cancellation for Non-Payment.** Cancellation for non-payment of premium shall be effective 10 business days after written notice is mailed to the member insured at the address shown on the Declarations.

Return premium amounts of less than $25 shall not be refunded unless requested by the insured.

---

## II. INSURANCE COVERAGE

### A. First-Party Coverages

[Source: SPRO-G134550909, pp. 1-8]

**Coverage Territory.** Coverage territory is worldwide for first-party cyber incidents. For third-party liability coverages, claims must be brought within the United States of America, its territories and possessions. [Source: SPRO-G134550909, Conditions]

CyberTech RRG policies shall provide the following first-party coverages, subject to the terms, conditions, exclusions, and limits stated in the policy form:

1. **Data Compromise Response Expenses.** Covers reasonable and necessary costs incurred by the insured in response to a data compromise, including forensic investigation, legal review, notification to affected individuals, credit monitoring services, public relations expenses, and regulatory fines and penalties arising from the compromise.
2. **Business Interruption Coverage.** Covers loss of business income and extra expense incurred by the insured as a direct result of a total or partial interruption of the insured's computer system caused by a cyber incident, subject to an 8-hour waiting period.
3. **Cyber Extortion Coverage.** Covers ransom payments and related expenses incurred by the insured in response to a credible cyber extortion threat, subject to prior approval by CyberTech RRG.
4. **Data Recovery Coverage.** Covers reasonable and necessary costs to restore, recreate, or recollect electronic data that has been destroyed, corrupted, or made inaccessible as a result of a cyber incident.
5. **Reputational Harm Coverage.** Covers loss of business income attributable to a measurable decline in customers or revenue directly resulting from a covered cyber incident that becomes publicly known.
6. **PCI-DSS Assessment Coverage.** Covers payment card industry data security standard assessments, fines, and penalties imposed on the insured as a result of a covered data compromise involving payment card data. [modified — elevated from a sub-coverage to standalone coverage to reflect the frequency of PCI assessments for tech companies; Source: SPRO-G134550909, p. 5]

### B. Third-Party Coverages

[Source: SPRO-G134550909, pp. 8-12; SELC-132037951, Rule 7016.19]

CyberTech RRG policies shall provide the following third-party coverages:

1. **Information Security and Privacy Liability.** Covers loss and defense costs arising from claims made against the insured alleging failure to protect personal information, confidential corporate information, or third-party data, or failure to maintain the security of the insured's computer system.
2. **Regulatory Defense and Penalties.** Covers defense costs incurred in regulatory proceedings and regulatory fines and penalties imposed on the insured as a result of a violation of any privacy regulation, to the extent such fines and penalties are insurable under applicable law.
3. **Website Media Content Liability.** Covers loss and defense costs arising from claims made against the insured alleging defamation, invasion of privacy, or infringement of copyright arising from content published on the insured's website or social media accounts.

### C. Optional Endorsements

[Source: SELC-132037951, Rule 7016.23F]

The following optional endorsements shall be available at the additional premium indicated (expressed as a percentage of the base policy premium):


| Endorsement                            | Additional Premium   |
| -------------------------------------- | -------------------- |
| Social Engineering Fraud               | +10%                 |
| Consequential Reputational Loss        | +5%                  |
| Criminal Reward                        | +3%                  |
| Supplemental Extended Reporting Period | See Section IV       |
| Voluntary Shutdown Coverage            | [OPEN — pricing TBD] |


Voluntary Shutdown Coverage is a new endorsement not present in the precedent filings. It covers business interruption losses resulting from the insured's voluntary shutdown of computer systems to prevent the spread of malware or contain a cyber incident in progress. [modified — novel coverage for proactive incident response]

---

## III. LIMITS OF LIABILITY

[Source: SELC-132037951, Rule 7016.14, p. 25; SERT-5SSLYN344, p. 9]

The following per-claim and aggregate limits of liability shall be available:


| Limit Option | Per Claim  | Aggregate  |
| ------------ | ---------- | ---------- |
| $100,000     | $100,000   | $100,000   |
| $250,000     | $250,000   | $250,000   |
| $500,000     | $500,000   | $500,000   |
| $1,000,000   | $1,000,000 | $1,000,000 |
| $2,000,000   | $2,000,000 | $2,000,000 |
| $5,000,000   | $5,000,000 | $5,000,000 |


Limits above $5,000,000 shall be available on a refer-to-company basis. [OPEN — Limits above $5,000,000 require reinsurer approval and may not be available at launch.]

The aggregate limit is the maximum amount payable under the policy for all claims during the policy period.

**Defense Costs Within Limits.** This is a duty-to-defend, costs-within-limits policy. Defense costs are included within and erode the applicable limits of liability. A $1,000,000 aggregate limit covers both settlements and defense costs combined; it is not $1,000,000 for settlements plus unlimited defense. This is standard for cyber liability policies but differs from some general liability forms where defense costs are outside the limit.

---

## IV. EXTENDED REPORTING PERIOD

[Source: SERT-5SSLYN344, pp. 9-11; SELC-132037951, Rule 7016.23F]

Upon cancellation or non-renewal of a claims-made policy (other than for non-payment of premium or fraud), the insured shall have the right to purchase an Extended Reporting Period (ERP) at the following rates:


| ERP Duration | Premium (% of Expiring Annual Premium) |
| ------------ | -------------------------------------- |
| 1 Year       | 100%                                   |
| 2 Years      | 150%                                   |
| 3 Years      | 200%                                   |


The ERP provides coverage for claims first made and reported during the extended reporting period for wrongful acts that occurred after the retroactive date and before the policy expiration date. The ERP does not reinstate or increase the aggregate limit of liability.

The insured must elect and pay for the ERP within 30 days of the policy expiration or cancellation date. Once purchased, the ERP is non-cancellable.

---

## V. RRG MEMBER REQUIREMENTS

[Source: 15 U.S.C. Section 3901 et seq.; ICI Mutual SEC filing; Captive.com]

All policyholders of CyberTech RRG must be members of the risk retention group. There are no exceptions to this requirement.

**Capital Contribution.** Each member shall make an initial capital contribution of $5,000. Capital contributions shall be held in the RRG's surplus account and are refundable upon voluntary withdrawal from membership, subject to a holding period and board approval. [OPEN — Final capital contribution amount to be determined by the board of directors. $5,000 is a recommended amount based on industry precedent for small RRGs. Holding period (12, 24, or 36 months) to be set by board.]

**Governance.** Members are entitled to participate in the governance of CyberTech RRG, including voting on the board of directors and receiving annual financial statements.

**Dividend Distributions.** Members shall be entitled to receive distributions of surplus as declared by the board of directors. Distributions are contingent on the RRG maintaining surplus in excess of regulatory minimums and board-determined capital adequacy targets.

**State Regulatory Requirements.** Each state in which CyberTech RRG operates may require specific regulatory exception pages, additional disclosures, or state-specific policy amendments beyond the mandatory RRG notice below. [OPEN -- State exception pages not yet developed. This is a post-filing deliverable for each operating state.]

**Mandatory Disclosure.** The following notice must appear on the declarations page and policy jacket of every policy issued by CyberTech RRG:

> "This policy is issued by your risk retention group. Your risk retention group may not be subject to all of the insurance laws and regulations of your state. State insurance insolvency guaranty funds are not available for your risk retention group."

[Source: 15 U.S.C. Section 3902(a)(1)]

---

## VI. RATE PAGES

Complete rate tables, loss cost derivations, expense load calculations, increased limits factors, schedule rating worksheets, and premium calculator are provided in 02_Base_Rates_v1.xlsx. The following sheets are available:

- **Assumptions** — All input parameters with source citations
- **Loss Cost Model** — Frequency x LEV(basic limit) by tier
- **Expense Load** — Component breakdown with Selective comparison
- **Rate Tables** — Full rate matrix (tier x limit x size factor)
- **Increased Limits Factors** — ILF tables by tier with methodology
- **Schedule Rating** — Factor worksheet with CUO approval thresholds
- **Premium Calculator** — Worked example with verification

All rates are subject to annual review. Rate changes shall be filed with the Georgia Office of the Commissioner of Insurance and applicable state regulators as required.

---

*End of Underwriting Guidelines and Rating Plan. Draft v1.*