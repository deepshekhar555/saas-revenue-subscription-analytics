# Production SaaS Source and BI Completion Status

## Production source

Stripe was identified by the project owner as the approved billing source. Use read-only Stripe exports plus approved marketing-spend and gross-margin records. Stripe data must be normalized into these files under `data/raw/`:

The CSV adapter accepts approved source data in `data/raw/` under these exact names:

- `customers.csv`
- `subscriptions.csv`
- `subscription_events.csv`
- `marketing_spend.csv`

The owner confirmed the exports will be placed in the workspace, but none of the four production CSVs is present yet. Template files document the required fields. The adapter exits when files or required columns are absent and does not produce fake production values. Production calculations have not been run because the source files are not present.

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

Power BI Desktop was installed from Microsoft Store on this Windows machine. A PBIP demo project is available at `reports/powerbi/SaaS_Revenue_Analytics.pbip`. It contains a SaaS summary page based on the project's synthetic monthly KPI CSV and a separate public Telco churn benchmark page. The pages are explicitly labeled so the public benchmark is not presented as SaaS revenue, CAC, or LTV.

The generated project has 15 JSON definition files, two report pages, and two semantic-model tables; JSON parsing passed. Attempts to open it in Desktop did not load the project (the Desktop windows remained on “Untitled”), so the PBIP is not Desktop-validated and no `.pbix` has been created. The project embeds summary data and is not connected to refreshable source files. Approved Stripe exports remain absent, so no production report, source reconciliation, or production MRR/CAC/LTV validation is available. The DAX measures and model handoff are preparatory materials, not a validated production model.
