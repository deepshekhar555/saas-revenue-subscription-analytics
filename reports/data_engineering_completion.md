# Data and KPI Engineering Completion Report

## Completed locally

- Preserved raw/interim/processed repository structure.
- Added a 50,000-customer synthetic source model.
- Added synthetic lifecycle events for new subscriptions, upgrades, downgrades, cancellations, discounts, and cancellation reasons.
- Added recurring price, discount, tax, refund, currency, and monthly snapshot fields.
- Added acquisition channel marketing-spend tables.
- Added gross-margin fields for synthetic LTV contribution analysis.
- Implemented monthly MRR, MRR movement, customer churn, revenue churn, active customers, and active subscriptions.
- Implemented cohort retention outputs.
- Implemented separate CAC and LTV proxy calculation scripts.
- Implemented a real-source schema validator.
- Documented the distinction between synthetic demo values and real business evidence.

## Real-source blockers

The following approved real source files are not available in the workspace:

- `data/raw/customers.csv`
- `data/raw/subscriptions.csv`
- `data/raw/subscription_events.csv`
- `data/raw/marketing_spend.csv`

Because source records are absent, real CAC, real LTV, real refunds, real currency conversion, and real expansion/contraction MRR cannot be validated.

## Current limitation

The expanded generator timed out or was interrupted during NumPy startup in this environment. The previous 50,000-customer and 440,789-snapshot demo remains available and is sufficient for pipeline development. The newly defined source schema is ready for execution once NumPy/Pandas startup is stable or the real approved files are supplied.
