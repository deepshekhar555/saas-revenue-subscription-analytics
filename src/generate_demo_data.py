from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

rng = np.random.default_rng(20261201)
customer_ids = np.arange(1001, 51001)
channels = ["organic", "paid_search", "partner", "event"]
acquisition_channel = rng.choice(channels, len(customer_ids), p=[0.35, 0.30, 0.20, 0.15])
customers = pd.DataFrame({
    "customer_id": customer_ids,
    "acquisition_channel": acquisition_channel,
    "country": rng.choice(["US", "UK", "CA", "DE"], len(customer_ids), p=[0.45, 0.25, 0.15, 0.15]),
    "currency": rng.choice(["USD", "GBP", "CAD", "EUR"], len(customer_ids), p=[0.45, 0.25, 0.15, 0.15]),
    "gross_margin_pct": rng.uniform(0.62, 0.88, len(customer_ids)).round(4),
})

months = pd.date_range("2025-01-01", "2026-06-01", freq="MS")
plan_prices = {"Starter": 29, "Growth": 79, "Scale": 149}
subscriptions = []
events = []

for customer_id in customer_ids:
    start = pd.Timestamp(rng.choice(months, p=np.ones(len(months)) / len(months)))
    plan = rng.choice(list(plan_prices), p=[0.45, 0.40, 0.15])
    is_annual = rng.random() < 0.20
    status = "active"
    end = pd.NaT
    cancelled_at = pd.NaT

    events.append({"event_id": f"EV-{customer_id}-NEW", "customer_id": customer_id, "event_month": start,
                   "event_type": "new", "old_plan": None, "new_plan": plan,
                   "cancellation_reason": None, "discount_pct": 0.0})

    for month in months:
        if month < start:
            continue

        if status == "active" and rng.random() < 0.012:
            status = "cancelled"
            cancelled_at = month
            events.append({"event_id": f"EV-{customer_id}-CAN-{month.strftime('%Y%m')}", "customer_id": customer_id,
                           "event_month": month, "event_type": "cancellation", "old_plan": plan, "new_plan": None,
                           "cancellation_reason": rng.choice(["price", "unused", "feature_gap", "competitor", "unknown"]),
                           "discount_pct": 0.0})
            end = month
            break

        if status == "active" and rng.random() < 0.018:
            possible_plans = list(plan_prices)
            old_plan = plan
            direction = rng.choice(["upgrade", "downgrade"])
            plan_index = possible_plans.index(plan)
            if direction == "upgrade" and plan_index < 2:
                plan = possible_plans[plan_index + 1]
                event_type = "upgrade"
            elif direction == "downgrade" and plan_index > 0:
                plan = possible_plans[plan_index - 1]
                event_type = "downgrade"
            else:
                event_type = None
            if event_type:
                events.append({"event_id": f"EV-{customer_id}-{event_type}-{month.strftime('%Y%m')}", "customer_id": customer_id,
                               "event_month": month, "event_type": event_type, "old_plan": old_plan, "new_plan": plan,
                               "cancellation_reason": None, "discount_pct": 0.0})

        discount_pct = 0.20 if is_annual and rng.random() < 0.55 else 0.0
        monthly_price = plan_prices[plan] / 12 if is_annual else plan_prices[plan]
        monthly_price *= 1 - discount_pct

        subscriptions.append({
            "subscription_id": f"SUB-{customer_id}-{start.strftime('%Y%m')}",
            "customer_id": customer_id,
            "plan": plan,
            "billing_interval": "annual" if is_annual else "monthly",
            "currency": customers.loc[customers.customer_id == customer_id, "currency"].iloc[0],
            "recurring_price": plan_prices[plan],
            "discount_pct": discount_pct,
            "taxes": 0.0,
            "refund_amount": 0.0,
            "monthly_price": round(monthly_price, 2),
            "start_date": start,
            "snapshot_month": month,
            "status": status,
            "cancellation_date": cancelled_at,
        })

subscriptions_df = pd.DataFrame(subscriptions)
events_df = pd.DataFrame(events)

channels_spend = {"organic": 0, "paid_search": 85000, "partner": 55000, "event": 35000}
marketing = pd.DataFrame([
    {"month": month, "acquisition_channel": channel, "marketing_spend": channels_spend[channel]}
    for month in months for channel in channels
])

customers.to_csv(RAW_DIR / "demo_customers.csv", index=False)
subscriptions_df.to_csv(RAW_DIR / "demo_subscriptions.csv", index=False)
events_df.to_csv(RAW_DIR / "demo_subscription_events.csv", index=False)
marketing.to_csv(RAW_DIR / "demo_marketing_spend.csv", index=False)
print(f"Generated {len(customers):,} demo customers, {len(subscriptions_df):,} snapshots, {len(events_df):,} events")
