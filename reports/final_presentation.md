# SaaS Revenue and Subscription Analytics

## Slide 1 - Title

**SaaS Revenue and Subscription Analytics**  
Qveto Technologies Intern Project 2

Prepared for: Project review and viva  
Scope: Public real churn evidence, synthetic SaaS demonstration, and blocked production source

---

## Slide 2 - Business Problem

- SaaS teams need a reliable view of recurring revenue, customer movement, churn, retention, and growth efficiency.
- The project must distinguish observed real evidence from synthetic demonstration and approved production results.
- The main risk is presenting a synthetic or cross-sectional source as production SaaS performance.

---

## Slide 3 - Source Map

| Source | Records | Supported use |
|---|---:|---|
| Public Telco Customer Churn | 7,043 | Observed customer-churn comparisons |
| Synthetic SaaS lifecycle | 50,000 customers; 437,158 snapshots | KPI, bridge, cohort, CAC/LTV proxy demonstration |
| Approved production billing/export | Not supplied | Production MRR, CAC, LTV, and forecast evidence |

The public source is a cross-sectional churn snapshot. It is not a SaaS billing ledger.

---

## Slide 4 - Data Quality

- Public customer IDs are unique.
- No missing public customer IDs or unknown churn labels.
- Eleven `TotalCharges` values were converted to missing numeric values.
- Synthetic customer-snapshot keys are unique and customer links are valid.
- Synthetic recurring prices are positive.
- Monthly MRR bridge is reconciled to opening MRR plus movements.
- Production adapter rejects missing files, required-column gaps, invalid IDs, unsupported statuses, non-numeric values, and non-finite values.

---

## Slide 5 - KPI Definitions

- **MRR:** recurring subscription value normalized to monthly USD.
- **Customer churn:** customers lost / customers at the start.
- **Revenue churn:** churned recurring revenue / opening MRR.
- **New MRR:** recurring value from newly acquired customers.
- **Expansion/contraction:** recurring-value change for retained subscriptions.
- **Cohort retention:** retained customers / cohort size at acquisition month.
- **CAC:** marketing spend / newly acquired customers.
- **LTV:** production lifetime value requires observed customer revenue history and margin; current outputs are labeled proxies.

---

## Slide 6 - Public Real Findings

| Measure | Result |
|---|---:|
| Overall customer churn | 26.537% |
| Month-to-month contract churn | 42.710% |
| Fiber-optic churn | 41.893% |
| Electronic-check churn | 45.285% |

These are associations in a cross-sectional snapshot. They do not establish causation.

---

## Slide 7 - Synthetic SaaS Findings

- Demonstration run: June 2026 closing MRR of **$2,491,328.83**.
- Demonstration run: **44,774** active customers.
- MRR bridge reconciles opening MRR, new MRR, expansion, contraction, and churned MRR.
- Cohort retention demonstrates acquisition-month retention behavior.
- CAC and LTV outputs are synthetic proxies only.

These values are generated demonstration data, not real business performance.

---

## Slide 8 - Dashboard

Accessible standalone dashboard: `reports/dashboard.html`

- Overview of real and synthetic scope.
- Synthetic MRR trend and movement.
- Cohort retention.
- Public churn by contract, internet service, and payment method.
- Synthetic CAC and contribution-proxy LTV.
- Public churn-model benchmark.
- CSV export.

The PBIP project is a labeled demo source project. The HTML export is the verified accessible dashboard deliverable in this workspace.

---

## Slide 9 - Validation and Reproducibility

- Python pipeline regenerates synthetic inputs and analytical outputs.
- SQL queries provide monthly KPI and cohort calculations.
- Unit tests validate SaaS KPI behavior and production adapter reconciliation.
- Production adapter validates source files and rejects invalid production inputs.
- Dashboard totals should be compared with `data/processed/` analytical tables.
- The production adapter does not fabricate approved production results.

---

## Slide 10 - Recommendations

1. In public data, investigate month-to-month, fiber-optic, and electronic-check segments together.
2. Use controlled experiments before interpreting churn differences as causal effects.
3. Collect stable customer, subscription, event, billing, marketing-spend, currency, and margin identifiers.
4. Reconcile every production MRR bridge against current subscription balances.
5. Keep real, synthetic, and production views visibly separated.

---

## Slide 11 - Limitations

- Public Telco lacks historical subscription events, MRR history, marketing spend, currency, discounts, taxes, refunds, and margin.
- Synthetic data is illustrative and must not be treated as real performance.
- Predictive models are benchmark comparisons, not prospective production forecasts.
- Approved production billing/marketing exports are absent.
- Native `.pbix` publication and Power BI Desktop validation require the Desktop environment and approved source.

---

## Slide 12 - Viva

- Which KPIs are supported by real data, and which are synthetic?
- How is customer churn calculated?
- Why is `MonthlyCharges` not called MRR?
- What denominator is used for each segment rate?
- How does the MRR bridge reconcile?
- Which findings show correlation rather than causation?
- What external source is required before production CAC/LTV can be claimed?
- What is the difference between the verified HTML export and the demo PBIP?

