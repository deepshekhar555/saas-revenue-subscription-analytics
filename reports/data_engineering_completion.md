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

The deterministic demo generator completes locally and creates 50,000 synthetic
customers, 437,158 subscription snapshots, and 60,697 lifecycle events. NumPy and
Pandas startup is working. These remain generated test inputs, not production
evidence. The approved Stripe exports must still be supplied before production
metrics can be calculated or validated.
