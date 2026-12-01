from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
REPORT = ROOT / "reports"

for name in [
    "real_subscription_overview",
    "real_churn_by_contract",
    "real_churn_by_internet_service",
    "real_churn_by_payment_method",
]:
    pd.read_csv(PROCESSED / f"{name}.csv").to_csv(REPORT / f"power_bi_{name}.csv", index=False)

print("Wrote 4 real-source dashboard CSV exports.")
