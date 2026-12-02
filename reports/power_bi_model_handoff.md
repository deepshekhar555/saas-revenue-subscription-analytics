# Power BI Model Handoff

## Scope

Power BI Desktop is installed. This handoff still does not claim that a `.pbix` was created: Stripe production exports are not present yet, so the model has not been populated or validated against approved records.

## Required tables

- Date
- Customers
- Subscriptions
- SubscriptionEvents
- MarketingSpend

## Required relationships

- Date[date] -> SubscriptionEvents[event_date]
- Customers[customer_id] -> Subscriptions[customer_id]
- Customers[customer_id] -> SubscriptionEvents[customer_id]
- Customers[customer_id] -> MarketingSpend[acquisition_channel] is not a direct relationship; retain channel and month separately and calculate attributed CAC in SQL/Python.
- Use a separate month-end subscription snapshot table for historical active-customer and closing-MRR measures; a current-state Subscriptions table alone cannot reproduce past balances.

## Import steps

1. Load `data/raw/customers.csv`.
2. Load `data/raw/subscriptions.csv`.
3. Load `data/raw/subscription_events.csv`.
4. Load `data/raw/marketing_spend.csv`.
5. Convert event old/new monthly values to USD using each event's `fx_to_usd`.
6. Create a date table with contiguous dates and a month-end subscription snapshot table.
7. Import and validate the measures from `reports/power_bi_measures.dax` against the event-ledger exports.
8. Reconcile current subscription MRR to the final event-ledger closing MRR before publishing.

## Dashboard pages

- Revenue Overview
- Subscription Lifecycle
- Retention and Cohorts
- Growth Efficiency
- Model Lab

## Validation gates

- No negative or zero recurring prices unless approved.
- Every event has a valid customer and subscription ID.
- Multi-currency values use an explicit `fx_to_usd` rate.
- Taxes and one-time fees are excluded from MRR.
- Bridge variance must be zero or documented rounding tolerance.
- CAC remains blank when source spend or acquisition attribution is unavailable.
- Do not label the current-MRR contribution proxy as observed LTV; actual LTV requires paid-revenue history.
- Do not publish this handoff as a validated native model until source and Desktop validation are complete.
