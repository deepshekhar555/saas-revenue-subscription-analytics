# Real Subscription Churn Analysis Report

## Executive summary

This report uses the public Telco Customer Churn dataset, containing 7,043 customer records. It is real public source data, but it is not a complete SaaS subscription ledger.

- 1,869 of 7,043 customers are marked churned.
- Overall recorded customer churn is 26.537%.
- Average monthly charges are $64.76.
- The month-to-month contract group has the highest contract-level churn rate: 42.710% (1,655 of 3,875).
- Fiber-optic customers have 41.893% churn (1,297 of 3,096).
- Electronic-check customers have 45.285% churn (1,071 of 2,365).

## Method

Customer churn is calculated as churned customers divided by customers in the relevant scope. Monthly charges are a current-charge proxy, not audited monthly recurring revenue. Segment counts and denominators are retained in the supporting tables.

The source customer IDs are unique. The cleaned data has no missing customer IDs or unknown churn labels. Eleven `TotalCharges` values were converted to missing numeric values.

## Contract findings

| Contract | Customers | Churned | Churn rate |
|---|---:|---:|---:|
| Month-to-month | 3,875 | 1,655 | 42.710% |
| One year | 1,473 | 166 | 11.270% |
| Two year | 1,695 | 48 | 2.832% |

Month-to-month customers show much more churn than committed contract groups. This is an association in a cross-sectional snapshot, not evidence that contract type causes churn.

## Internet-service findings

| Internet service | Customers | Churned | Churn rate |
|---|---:|---:|---:|
| Fiber optic | 3,096 | 1,297 | 41.893% |
| DSL | 2,421 | 459 | 18.959% |
| No internet | 1,526 | 113 | 7.405% |

Fiber-optic customers have the highest observed churn rate. Follow-up research should test service reliability, price sensitivity, support experience, onboarding, and competitor offers.

## Payment-method findings

| Payment method | Customers | Churned | Churn rate |
|---|---:|---:|---:|
| Electronic check | 2,365 | 1,071 | 45.285% |
| Mailed check | 1,612 | 308 | 19.107% |
| Bank transfer (automatic) | 1,544 | 258 | 16.710% |
| Credit card (automatic) | 1,522 | 232 | 15.243% |

Electronic-check customers have the highest observed churn rate. Automatic payment methods are associated with lower churn in this snapshot, but the source does not establish a causal effect.

## Recommended actions

1. Prioritize month-to-month fiber-optic customers with electronic-check payment for retention outreach.
2. Use a controlled offer test rather than assuming every high-churn segment needs a discount.
3. Investigate price, service quality, payment failures, support interactions, and cancellation reasons.
4. Track customer retention over time instead of using one current-charge snapshot.
5. Compare contract renewal and payment results across equivalent customer cohorts.

## Limitations

The source lacks reporting-month snapshots, subscription start/end history, upgrades, downgrades, reactivations, discounts, taxes, refunds, currencies, marketing spend, cancellation reasons, and customer margin history. It cannot support defensible MRR, MRR movement, revenue churn, CAC, or LTV calculations. The monthly-charge sum is a charge proxy and must not be described as audited MRR.

## Data requirements for full SaaS analysis

For the remaining metrics, the project needs customer, subscription, event, billing, and marketing-spend tables with stable IDs and dates. Required fields include customer ID, subscription ID, plan, status, start/end dates, billing interval, recurring price, currency, discount, tax, refund, event type, event date, cancellation reason, marketing spend, channel, and margin or cost data.
