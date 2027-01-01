# Data quality notes (synthetic demo data)

- No exact duplicate rows were found in the CSV files checked.
- cancellation_date is blank in all subscription rows, so it cannot be used for churn timing.
- Blank old_plan, new_plan and cancellation_reason values appear to depend on event type. This still needs confirmation.
- CAC is blank for the organic channel (18 rows) because its recorded marketing spend is zero, so CAC is not reported for it.
