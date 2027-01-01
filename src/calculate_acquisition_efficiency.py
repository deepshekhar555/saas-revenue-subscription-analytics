from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

customers = pd.read_csv(RAW / "demo_customers.csv", parse_dates=False)
marketing = pd.read_csv(RAW / "demo_marketing_spend.csv", parse_dates=["month"])
subscriptions = pd.read_csv(RAW / "demo_subscriptions.csv", parse_dates=["snapshot_month", "start_date"])

subscriptions["snapshot_month"] = subscriptions.snapshot_month.dt.to_period("M").dt.to_timestamp()
new_customers = (subscriptions.sort_values(["customer_id", "snapshot_month"])
                 .drop_duplicates("customer_id")
                 [["customer_id", "snapshot_month"]]
                 .rename(columns={"snapshot_month": "acquisition_month"}))
new_customers = new_customers.merge(customers[["customer_id", "acquisition_channel", "gross_margin_pct"]], on="customer_id", validate="one_to_one")

monthly_acquisition = (new_customers.groupby(["acquisition_month", "acquisition_channel"], as_index=False)
                       .agg(new_customers=("customer_id", "nunique")))
marketing["month"] = marketing.month.dt.to_period("M").dt.to_timestamp()

cac = marketing.merge(monthly_acquisition, left_on=["month", "acquisition_channel"], right_on=["acquisition_month", "acquisition_channel"], how="left")
cac["new_customers"] = cac.new_customers.fillna(0).astype(int)
cac["cac"] = cac.apply(
    lambda row: row.marketing_spend / row.new_customers
    if row.new_customers and row.marketing_spend > 0
    else float("nan"),
    axis=1,
)

customer_revenue = (subscriptions.groupby("customer_id", as_index=False)
                    .agg(total_mrr_history=("monthly_price", "sum"), active_months=("snapshot_month", "nunique")))
ltv = customer_revenue.merge(customers[["customer_id", "gross_margin_pct"]], on="customer_id", validate="one_to_one")
ltv["ltv_contribution_proxy"] = ltv.total_mrr_history * ltv.gross_margin_pct
ltv = ltv.merge(customers[["customer_id", "acquisition_channel"]], on="customer_id", validate="one_to_one")

ltv_summary = ltv.groupby("acquisition_channel", as_index=False).agg(
    customers=("customer_id", "nunique"),
    average_active_months=("active_months", "mean"),
    average_revenue_history=("total_mrr_history", "mean"),
    average_ltv_contribution=("ltv_contribution_proxy", "mean"),
)

cac.to_csv(PROCESSED / "monthly_cac.csv", index=False)
ltv_summary.to_csv(PROCESSED / "ltv_by_channel.csv", index=False)
ltv[["customer_id", "acquisition_channel", "active_months", "total_mrr_history", "gross_margin_pct", "ltv_contribution_proxy"]].to_csv(PROCESSED / "customer_ltv.csv", index=False)
print("Wrote monthly CAC and customer/channel LTV outputs.")
