# Final SaaS Revenue and Subscription Analytics Report

## 1. Business problem

Subscription businesses need a defensible view of recurring revenue, revenue
movement, churn, retention, acquisition efficiency, and the limitations of each
source. This project separates public churn evidence, synthetic SaaS
demonstrations, and production source requirements so those use cases are not
conflated.

## 2. Sources and scope

### Public source

The Telco Customer Churn source contains 7,043 customer records. It supports
observed customer-churn comparisons by contract, internet service, and payment
method. It does not contain a complete SaaS subscription-event ledger.

### Synthetic source

The project uses 50,000 synthetic customers and 437,158 synthetic monthly
subscription snapshots. These data demonstrate MRR normalization, movement,
churn, cohort retention, CAC/LTV proxy calculations, and dashboard behavior.
They are not real performance.

### Production source status

Approved production Stripe exports are not present. The repository contains
strict templates and an adapter, but it does not fabricate or claim production
validation.

## 3. Data-quality findings

- Real customer IDs are unique, complete, and paired with valid churn labels.
- Eleven public `TotalCharges` values are converted to missing numeric values.
- Synthetic customer and snapshot identifiers pass duplicate and link checks.
- Synthetic snapshots use positive recurring monthly prices.
- The MRR bridge reconciles monthly closing MRR against opening MRR, additions,
  expansion, contraction, and churn.

## 4. Key public findings

| Measure | Result |
|---|---:|
| Total customers | 7,043 |
| Churned customers | 1,869 |
| Overall customer churn | 26.537% |
| Month-to-month churn | 42.710% |
| Fiber-optic churn | 41.893% |
| Electronic-check churn | 45.285% |

These are associations in a cross-sectional snapshot. The source does not
establish causation.

![Observed customer churn by contract in the public Telco snapshot; counts are shown in the chart.](figures/public_churn_by_contract.png)

## 5. Synthetic SaaS findings

The synthetic pipeline produces monthly MRR, new MRR, expansion MRR,
contraction MRR, churned MRR, customer churn, revenue churn, and cohort
retention. The revenue bridge is checked so opening MRR plus movements equals
closing MRR.

In the reproducible demo run, June 2026 closing MRR is $2,491,328.83 across
44,774 active customers. These are generated values, not business results.

![Synthetic MRR trend for demonstration only.](figures/synthetic_mrr_trend.png)

New MRR represents newly acquired customers. Expansion and contraction represent
month-to-month recurring-price changes for retained customers. Churned MRR
represents the prior MRR of customers lost from the active set.

CAC and LTV are supported only as explicitly labeled demo proxies. The public
source cannot provide defensible CAC or LTV.

## 6. Churn-model benchmark

On a stratified 25% holdout of the public Telco dataset, Logistic Regression
achieves 0.8081 accuracy and 0.8464 ROC-AUC; K-Nearest Neighbors achieves 0.7740
accuracy and 0.8229 ROC-AUC. This is a benchmark, not a production prediction
system. The cross-sectional source and holdout evaluation do not establish
prospective business impact.

## 7. Dashboard

The [accessible standalone dashboard](dashboard.html) provides overview, revenue
movement, retention/cohort, and segment views. The
[PBIP demo project](powerbi/SaaS_Revenue_Analytics.pbip) contains synthetic
SaaS and public Telco pages. The HTML dashboard is the verified accessible
export for the current workspace and includes synthetic CAC and contribution
proxy views, with the dataset limitations shown in the interface.

## 8. Recommendations

1. In the public data, investigate month-to-month, fiber-optic, and
   electronic-check segments together before creating retention offers.
2. Use controlled experiments; do not interpret high churn rates as causal
   treatment effects.
3. Collect stable customer, subscription, event, billing, marketing-spend,
   and margin identifiers before calculating production CAC or LTV.
4. Reconcile every production MRR bridge against current subscription balances.
5. Refresh public and synthetic views separately and keep the data-scope notice
   visible.

## 9. Limitations

The public source lacks historical subscription events, customer revenue history,
marketing spend, currency, discounts, taxes, refunds, and margin. The synthetic
source is illustrative. Predictive models support a benchmark comparison only and
are not production customer-forecast evidence. The approved production model
remains blocked until source exports are supplied and validated.
