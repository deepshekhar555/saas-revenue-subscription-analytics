# Production SaaS Source and BI Completion Status

## Production source

No billing provider or approved production export was supplied in this workspace. The safest source choice is a read-only export from the billing system the business already uses, accompanied by finance/marketing spend exports. Do not select or claim Stripe (or another provider) without confirming it is the live source of record.

The CSV adapter accepts approved source data in `data/raw/` under these exact names:

- `customers.csv`
- `subscriptions.csv`
- `subscription_events.csv`
- `marketing_spend.csv`

Template files document the required fields. The adapter exits when files or required columns are absent and does not produce fake production values. Production calculations have not been run because the source files are not present.

## Production MRR, movement, CAC, and LTV

The calculation code supports:

- Monthly normalization for annual plans.
- Discount, currency, tax, and refund field handling.
- Event-sourced new, expansion, contraction, and churned MRR.
- Customer and revenue churn from the event ledger.
- Monthly event-ledger bridges and a final reconciliation to the current subscription balance.
- Channel-attributed CAC after FX conversion.
- A current-MRR contribution proxy when gross-margin data exists.

The LTV output is a current-MRR contribution proxy, not observed lifetime value. Actual LTV requires paid-revenue history and an agreed lifetime definition. CAC requires spend that can be attributed by month and acquisition channel. Until approved production files are supplied, production MRR, churn, CAC, LTV, and source reconciliation remain unvalidated.

Event history must be complete from the first paid subscription event through the present; the adapter starts the event ledger at zero and fails if the final balance does not match the current subscription source. `event_date` must include precise timestamps when a subscription has multiple events on the same day so the event order can be verified. Event `old_monthly_value` and `new_monthly_value` must already be monthly recurring values after discounts and before tax/refunds; `fx_to_usd` converts those event values to USD. Annual subscription prices are normalized to monthly values by the calculation code. Marketing spend is converted with its row-level `fx_to_usd`.

Run the production adapter only after placing the approved exports in `data/raw/`:

```powershell
python src/calculate_production_saas_metrics.py
```

It writes monthly KPIs, channel CAC, the current-MRR contribution proxy, and the final subscription/event-ledger reconciliation under `data/processed/`. A synthetic fixture in the unit tests checks annual normalization, event movements, churn, CAC, and source reconciliation; it is not production evidence.

## Native Power BI

A native `.pbix` cannot be created in this environment because Power BI Desktop is not installed. The Microsoft Store installation attempt failed with error `0x80073cf4` (insufficient disk space), and only about 0.8 GB was free. The DAX measures and model handoff are preparatory materials, not a validated native Power BI model.
