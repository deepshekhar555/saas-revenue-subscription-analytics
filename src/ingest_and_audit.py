from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
INTERIM_DIR = ROOT / "data" / "interim"
PROCESSED_DIR = ROOT / "data" / "processed"

INTERIM_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

customers = pd.read_csv(RAW_DIR / "demo_customers.csv")
subscriptions = pd.read_csv(RAW_DIR / "demo_subscriptions.csv", parse_dates=["start_date", "snapshot_month", "cancellation_date"])

checks = {
    "customer_rows": len(customers),
    "subscription_snapshot_rows": len(subscriptions),
    "duplicate_customer_ids": int(customers["customer_id"].duplicated().sum()),
    "missing_customer_ids": int(customers["customer_id"].isna().sum()),
    "missing_subscription_customer_ids": int(subscriptions["customer_id"].isna().sum()),
    "duplicate_subscription_customer_month": int(subscriptions.duplicated(["subscription_id", "snapshot_month"], keep=False).sum()),
    "nonpositive_monthly_price": int((subscriptions["monthly_price"] <= 0).sum()),
    "unknown_customer_links": int((~subscriptions["customer_id"].isin(customers["customer_id"])).sum()),
}

subscriptions["snapshot_month"] = subscriptions["snapshot_month"].dt.to_period("M").dt.to_timestamp()
subscriptions["start_date"] = subscriptions["start_date"].dt.to_period("M").dt.to_timestamp()
subscriptions["billing_interval"] = subscriptions["billing_interval"].str.lower()
subscriptions["status"] = subscriptions["status"].str.lower()

cleaned = subscriptions.merge(customers, on="customer_id", how="left", validate="many_to_one")
cleaned.to_csv(INTERIM_DIR / "subscriptions_cleaned.csv", index=False)

monthly = (cleaned.loc[cleaned["status"] == "active"]
           .groupby(["snapshot_month", "plan", "billing_interval", "acquisition_channel"])
           .agg(active_subscriptions=("subscription_id", "nunique"), mrr=("monthly_price", "sum"))
           .reset_index())
monthly.to_csv(PROCESSED_DIR / "monthly_saas_kpis.csv", index=False)

pd.Series(checks).rename("count").rename_axis("check").to_csv(INTERIM_DIR / "data_quality_audit.csv")
print(pd.Series(checks).to_string())
print("\nWrote cleaned interim and monthly processed datasets.")
