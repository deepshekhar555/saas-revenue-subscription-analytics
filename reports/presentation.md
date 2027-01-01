# SaaS Revenue and Subscription Analytics

## Presentation flow

1. **Title** - SaaS Revenue and Subscription Analytics
2. **Business problem** - Recurring revenue, churn, retention, and growth efficiency
3. **Source map** - Public real, synthetic demo, and blocked production Stripe scope
4. **Data quality** - Record counts, duplicate checks, missing values, and exclusions
5. **KPI definitions** - MRR, movements, churn, cohorts, CAC, and LTV
6. **Public findings** - Contract, internet-service, and payment-method churn
7. **Synthetic SaaS findings** - MRR trend, bridge, cohort retention
8. **Dashboard** - Accessible HTML export and demo PBIP
9. **Validation** - Source reconciliation, unit tests, and KPI bridge checks
10. **Recommendations and limitations** - Next source and controlled-retention steps

## 1. Business Problem

SaaS teams need a reliable view of recurring revenue, churn, retention, subscription movement, and growth efficiency. The project combines an accessible public churn source with a synthetic SaaS lifecycle dataset for pipeline demonstration.

## 2. Data Sources

- Real public source: 7,043 Telco Customer Churn records.
- Synthetic source: 50,000 demo customers and 437,158 subscription snapshots.
- The synthetic values are not real business performance.

## 3. Data Quality

- Unique real customer IDs.
- No missing real customer IDs or unknown churn labels.
- Eleven `TotalCharges` values require missing-value handling.
- Synthetic source has no duplicate customer-snapshot keys or unknown customer links.

## 4. Key Real Findings

- Overall customer churn: 26.537%.
- Month-to-month contract churn: 42.710%.
- Fiber-optic churn: 41.893%.
- Electronic-check churn: 45.285%.

## 5. Synthetic SaaS KPIs

- MRR trend.
- New MRR.
- Churned MRR.
- Customer and revenue churn.
- Opening/closing MRR revenue bridge.
- Cohort retention.
- CAC and LTV proxy scripts with explicit limitations.

## 6. Dashboard Design

The accessible HTML dashboard contains:

- Revenue overview.
- Real and synthetic data filters.
- MRR trend.
- MRR movement bridge.
- Cohort retention matrix.
- Contract, internet-service, and payment-method churn views.
- Synthetic CAC and LTV contribution-proxy views.
- Public-data churn-model benchmark.
- CSV export.

The Power BI PBIP is a demo source project, not the verified dashboard deliverable.
The standalone accessible HTML export is included because it meets the project
rules' dashboard-or-accessible-export option.

## 7. Recommendations

- Prioritize month-to-month fiber-optic customers using electronic checks.
- Test retention offers rather than assuming contract conversion is causal.
- Investigate service quality, price, payment failures, support, and competition.
- Build time-series subscription event collection before forecasting or LTV conclusions.

## 8. Limitations

The public source is a cross-sectional churn snapshot. It does not include MRR history, subscription events, marketing spend, currencies, refunds, taxes, or customer margin history. Synthetic findings must not be treated as real performance.

## Viva Questions

- Which KPIs are supported by real data, and which are synthetic?
- How is customer churn calculated?
- Why is `MonthlyCharges` not called MRR?
- What is the denominator for each segment rate?
- How does the MRR bridge reconcile?
- Which findings show correlation rather than causation?
