from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"

INTERIM.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

customers = pd.read_csv(RAW / "demo_customers.csv")
snapshots = pd.read_csv(RAW / "demo_subscriptions.csv", parse_dates=["start_date", "snapshot_month", "cancellation_date"])
snapshots["snapshot_month"] = snapshots["snapshot_month"].dt.to_period("M").dt.to_timestamp()
snapshots["start_date"] = snapshots["start_date"].dt.to_period("M").dt.to_timestamp()
duplicate_customer_mask = customers.customer_id.duplicated(keep=False)
duplicate_snapshot_mask = snapshots.duplicated(["subscription_id", "snapshot_month"], keep=False)

quality = pd.DataFrame([
    {"check": "customer_rows", "passed": len(customers), "failed": 0},
    {"check": "duplicate_customer_ids", "passed": int((~duplicate_customer_mask).sum()), "failed": int(duplicate_customer_mask.sum())},
    {"check": "missing_customer_ids", "passed": int(customers.customer_id.notna().sum()), "failed": int(customers.customer_id.isna().sum())},
    {"check": "missing_subscription_customer_ids", "passed": int(snapshots.customer_id.notna().sum()), "failed": int(snapshots.customer_id.isna().sum())},
    {"check": "unknown_customer_links", "passed": int(snapshots.customer_id.isin(customers.customer_id).sum()), "failed": int((~snapshots.customer_id.isin(customers.customer_id)).sum())},
    {"check": "nonpositive_monthly_price", "passed": int((snapshots.monthly_price > 0).sum()), "failed": int((snapshots.monthly_price <= 0).sum())},
    {"check": "overlapping_subscription_snapshot_keys", "passed": int((~duplicate_snapshot_mask).sum()), "failed": int(duplicate_snapshot_mask.sum())},
])

clean = snapshots.merge(customers, on="customer_id", how="left", validate="many_to_one")
clean.to_csv(INTERIM / "subscriptions_cleaned.csv", index=False)
quality.to_csv(INTERIM / "data_quality_audit.csv", index=False)

active = clean[clean.status == "active"].copy()
months = sorted(clean.snapshot_month.unique())
month_records = []

for index, month in enumerate(months):
    current = active[active.snapshot_month == month]
    current_customers = set(current.customer_id)
    mrr = current.monthly_price.sum()

    if index:
        prior_month = months[index - 1]
        prior = active[active.snapshot_month == prior_month]
        prior_customers = set(prior.customer_id)

        prior_subscription = prior.set_index("customer_id")["monthly_price"]
        current_subscription = current.set_index("customer_id")["monthly_price"]

        new_customers = current_customers - prior_customers
        lost_customers = prior_customers - current_customers
        retained_customers = current_customers & prior_customers

        new_mrr = current_subscription.loc[current_subscription.index.isin(new_customers)].sum()
        churned_mrr = prior_subscription.loc[prior_subscription.index.isin(lost_customers)].sum()

        expansion_mrr = 0.0
        contraction_mrr = 0.0
        for customer_id in retained_customers:
            difference = current_subscription.loc[customer_id] - prior_subscription.loc[customer_id]
            if difference > 0:
                expansion_mrr += difference
            elif difference < 0:
                contraction_mrr += abs(difference)

        starting_customers = len(prior_customers)
        starting_mrr = prior.monthly_price.sum()
        customer_churn = len(lost_customers) / starting_customers * 100 if starting_customers else 0
        revenue_churn = churned_mrr / starting_mrr * 100 if starting_mrr else 0
    else:
        new_customers = current_customers
        lost_customers = set()
        new_mrr = mrr
        expansion_mrr = contraction_mrr = churned_mrr = 0.0
        customer_churn = revenue_churn = 0.0

    month_records.append({
        "reporting_month": pd.Timestamp(month),
        "active_customers": len(current_customers),
        "active_subscriptions": int(current.subscription_id.nunique()),
        "mrr": round(mrr, 2),
        "new_mrr": round(new_mrr, 2),
        "expansion_mrr": round(expansion_mrr, 2),
        "contraction_mrr": round(contraction_mrr, 2),
        "churned_mrr": round(churned_mrr, 2),
        "new_customers": len(new_customers),
        "lost_customers": len(lost_customers),
        "customer_churn_pct": round(customer_churn, 4),
        "revenue_churn_pct": round(revenue_churn, 4),
    })

kpis = pd.DataFrame(month_records)
for column in ["mrr", "new_mrr", "expansion_mrr", "contraction_mrr", "churned_mrr"]:
    kpis[column] = kpis[column].round(2)
kpis["net_new_mrr"] = (kpis.new_mrr + kpis.expansion_mrr - kpis.contraction_mrr - kpis.churned_mrr).round(2)
kpis["opening_mrr"] = kpis["mrr"].shift(1).fillna(0).round(2)
kpis["bridge_closing_mrr"] = (
    kpis["opening_mrr"]
    + kpis["new_mrr"]
    + kpis["expansion_mrr"]
    - kpis["contraction_mrr"]
    - kpis["churned_mrr"]
).round(2)
kpis["bridge_variance"] = (kpis["mrr"] - kpis["bridge_closing_mrr"]).round(2)
kpis.to_csv(PROCESSED / "monthly_saas_kpis.csv", index=False)
figure, axis = plt.subplots(figsize=(10, 4.5))
axis.plot(kpis["reporting_month"], kpis["mrr"], color="#087c70", linewidth=2.5)
axis.fill_between(kpis["reporting_month"], kpis["mrr"], color="#087c70", alpha=0.12)
axis.set_title("Synthetic SaaS MRR Trend (Demo Data)")
axis.set_ylabel("Monthly recurring revenue (USD demo units)")
axis.set_xlabel("Reporting month")
axis.grid(axis="y", alpha=0.25)
figure.tight_layout()
figure.savefig(FIGURES / "synthetic_mrr_trend.png", dpi=160)
plt.close(figure)

bridge = kpis[[
    "reporting_month", "opening_mrr", "new_mrr", "expansion_mrr",
    "contraction_mrr", "churned_mrr", "bridge_closing_mrr", "mrr", "bridge_variance"
]]
bridge.to_csv(PROCESSED / "mrr_revenue_bridge.csv", index=False)

reconciliation = bridge[bridge["bridge_variance"].abs() > 0.01]
if not reconciliation.empty:
    reconciliation.to_csv(INTERIM / "mrr_reconciliation_failures.csv", index=False)

monthly_segment = (active.groupby(["snapshot_month", "plan", "acquisition_channel"], as_index=False)
                   .agg(active_customers=("customer_id", "nunique"), active_subscriptions=("subscription_id", "nunique"), mrr=("monthly_price", "sum")))
monthly_segment.to_csv(PROCESSED / "monthly_segment_kpis.csv", index=False)

first_paid_month = active.groupby("customer_id", as_index=False)["snapshot_month"].min().rename(columns={"snapshot_month": "cohort_month"})
cohort_base = active.merge(first_paid_month, on="customer_id", validate="many_to_one")
cohort_base["cohort_age"] = ((cohort_base.snapshot_month.dt.year - cohort_base.cohort_month.dt.year) * 12 + cohort_base.snapshot_month.dt.month - cohort_base.cohort_month.dt.month)
cohort = (cohort_base.groupby(["cohort_month", "cohort_age"], as_index=False)
          .agg(retained_customers=("customer_id", "nunique"), retained_mrr=("monthly_price", "sum")))
cohort_sizes = cohort_base.groupby("cohort_month")["customer_id"].nunique().rename("cohort_size")
cohort = cohort.join(cohort_sizes, on="cohort_month")
cohort["retention_pct"] = cohort.retained_customers / cohort.cohort_size * 100
cohort.to_csv(PROCESSED / "cohort_retention.csv", index=False)

manual = pd.DataFrame({
    "example": ["Starting 100 customers at $1,000 MRR; 10 churn; no reactivations", "Expansion and contraction offsets"],
    "calculated_customer_churn_pct": [10.0, 0.0],
    "calculated_revenue_churn_pct": [100.0, 0.0],
})
manual.to_csv(INTERIM / "manual_kpi_checks.csv", index=False)

print("QUALITY FAILURES")
print(quality[quality.failed > 0].to_string(index=False))
print("\nLATEST KPI")
print(kpis.tail(1).to_string(index=False))
print("\nWrote monthly, segment, cohort, quality, and manual-check outputs.")
