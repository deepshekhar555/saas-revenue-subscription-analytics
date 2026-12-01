from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"

INTERIM.mkdir(parents=True, exist_ok=True)
required = {
    "customers.csv": {"customer_id", "acquisition_channel", "country", "currency"},
    "subscriptions.csv": {"subscription_id", "customer_id", "plan", "billing_interval", "recurring_price", "currency", "start_date", "status"},
    "subscription_events.csv": {"event_id", "customer_id", "event_month", "event_type", "cancellation_reason"},
    "marketing_spend.csv": {"month", "acquisition_channel", "marketing_spend"},
}

results = []
for filename, expected in required.items():
    path = RAW / filename
    if not path.exists():
        results.append({"file": filename, "status": "missing", "missing_required_columns": "|".join(sorted(expected)), "row_count": 0})
        continue
    frame = pd.read_csv(path, nrows=5000)
    missing = expected.difference(frame.columns)
    results.append({"file": filename, "status": "ok" if not missing else "invalid", "missing_required_columns": "|".join(sorted(missing)), "row_count": len(pd.read_csv(path))})

pd.DataFrame(results).to_csv(INTERIM / "real_source_validation.csv", index=False)
print(pd.DataFrame(results).to_string(index=False))
