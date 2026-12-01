from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

rng = np.random.default_rng(20261201)
customer_ids = np.arange(1001, 51001)
customers = pd.DataFrame({
    "customer_id": customer_ids,
    "acquisition_channel": rng.choice(["organic", "paid_search", "partner", "event"], len(customer_ids), p=[0.35, 0.30, 0.20, 0.15]),
    "country": rng.choice(["US", "UK", "CA", "DE"], len(customer_ids), p=[0.45, 0.25, 0.15, 0.15]),
})

months = pd.date_range("2025-01-01", "2026-06-01", freq="MS")
plan_prices = {"Starter": 29, "Growth": 79, "Scale": 149}
subscriptions = []

for customer_id in customer_ids:
    start = rng.choice(months, p=np.ones(len(months)) / len(months))
    plan = rng.choice(list(plan_prices), p=[0.45, 0.40, 0.15])
    is_annual = rng.random() < 0.20
    status = "active"
    end = pd.NaT

    for month in months:
        if month < start:
            continue
        if status == "active" and rng.random() < 0.012:
            status = "cancelled"
            end = month
            break
        subscription_start = pd.Timestamp(start)
        subscriptions.append({
            "subscription_id": f"SUB-{customer_id}-{subscription_start.strftime('%Y%m')}",
            "customer_id": customer_id,
            "plan": plan,
            "billing_interval": "annual" if is_annual else "monthly",
            "monthly_price": plan_prices[plan] / 12 if is_annual else plan_prices[plan],
            "start_date": start,
            "snapshot_month": month,
            "status": status,
            "cancellation_date": pd.NaT,
        })

    if pd.notna(end):
        subscriptions[-1]["status"] = "cancelled"
        subscriptions[-1]["cancellation_date"] = end

subscriptions_df = pd.DataFrame(subscriptions)
customers.to_csv(RAW_DIR / "demo_customers.csv", index=False)
subscriptions_df.to_csv(RAW_DIR / "demo_subscriptions.csv", index=False)
print(f"Generated {len(customers):,} demo customers and {len(subscriptions_df):,} subscription snapshots")
