# Real Public Dataset Inventory

## Source

- Dataset: Telco Customer Churn
- Source URL: https://github.com/IBM/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv
- Local preserved copy: `data/raw/public_telco_customer_churn.csv`
- Rows: 7,043
- Columns: 21
- Customer ID field: `customerID`
- Revenue proxy field: `MonthlyCharges`
- Churn field: `Churn`
- Download date: 2026-12-01

## Supported real analysis

- Customer churn rate
- Churn by contract type
- Churn by internet-service type
- Churn by payment method
- Average monthly charges
- Average tenure
- Missing-value and duplicate-ID audits

## Unsupported SaaS metrics

This dataset does not contain:

- Subscription event dates or reporting-month snapshots
- Subscription start/end history for every customer
- Upgrade or downgrade event history
- Reactivation history
- Revenue bridge or MRR expansion/contraction
- Discounts, taxes, refunds, or currency conversion
- Marketing spend or acquisition cost attribution
- Customer-level margin history
- Defensible lifetime value

Therefore, `MonthlyCharges` is used only as a current-charge proxy. It must not be labeled as MRR, revenue churn, or recurring revenue. No expansion, contraction, churned MRR, CAC, or LTV is calculated from this source.

## Known quality issue

11 `TotalCharges` values were not numeric and were converted to missing values during cleaning.
