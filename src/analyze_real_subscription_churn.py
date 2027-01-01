from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"

INTERIM.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

source = pd.read_csv(RAW / "public_telco_customer_churn.csv")
source["TotalCharges"] = pd.to_numeric(source["TotalCharges"], errors="coerce")
source["ChurnFlag"] = source["Churn"].map({"Yes": 1, "No": 0})
source["is_senior"] = source["SeniorCitizen"].map({1: "Yes", 0: "No"})
duplicate_customer_mask = source["customerID"].duplicated(keep=False)

quality = pd.DataFrame([
    {"check": "source_rows", "passed": len(source), "failed": 0},
    {"check": "duplicate_customer_ids", "passed": int((~duplicate_customer_mask).sum()), "failed": int(duplicate_customer_mask.sum())},
    {"check": "missing_customer_ids", "passed": int(source["customerID"].notna().sum()), "failed": int(source["customerID"].isna().sum())},
    {"check": "missing_monthly_charges", "passed": int(source["MonthlyCharges"].notna().sum()), "failed": int(source["MonthlyCharges"].isna().sum())},
    {"check": "missing_total_charges", "passed": int(source["TotalCharges"].notna().sum()), "failed": int(source["TotalCharges"].isna().sum())},
    {"check": "unknown_churn_labels", "passed": int(source["ChurnFlag"].notna().sum()), "failed": int(source["ChurnFlag"].isna().sum())},
])

source.to_csv(INTERIM / "public_telco_cleaned.csv", index=False)
quality.to_csv(INTERIM / "public_real_data_quality.csv", index=False)

overview = pd.DataFrame([{
    "total_customers": source["customerID"].nunique(),
    "churned_customers": int(source["ChurnFlag"].sum()),
    "customer_churn_pct": round(source["ChurnFlag"].mean() * 100, 4),
    "monthly_charges_sum_proxy": round(source["MonthlyCharges"].sum(), 2),
    "average_monthly_charges": round(source["MonthlyCharges"].mean(), 2),
    "average_tenure_months": round(source["tenure"].mean(), 2),
}])
overview.to_csv(PROCESSED / "real_subscription_overview.csv", index=False)

contract = (source.groupby("Contract", as_index=False)
            .agg(customers=("customerID", "nunique"),
                 churned_customers=("ChurnFlag", "sum"),
                 average_monthly_charges=("MonthlyCharges", "mean"),
                 average_tenure_months=("tenure", "mean")))
contract["customer_churn_pct"] = contract["churned_customers"] / contract["customers"] * 100
contract.to_csv(PROCESSED / "real_churn_by_contract.csv", index=False)
contract_plot = contract.sort_values("customer_churn_pct")
figure, axis = plt.subplots(figsize=(9, 4.5))
bars = axis.barh(contract_plot["Contract"], contract_plot["customer_churn_pct"], color="#087c70")
axis.set_title("Public Telco Customer Churn by Contract")
axis.set_xlabel("Customer churn (%)")
axis.set_ylabel("Contract type")
axis.set_xlim(0, contract_plot["customer_churn_pct"].max() * 1.25)
axis.grid(axis="x", alpha=0.25)
for bar, row in zip(bars, contract_plot.itertuples(index=False)):
    axis.text(
        bar.get_width() + 0.5,
        bar.get_y() + bar.get_height() / 2,
        f"{row.customer_churn_pct:.1f}% (n={row.customers:,})",
        va="center",
        fontsize=9,
    )
figure.tight_layout()
figure.savefig(FIGURES / "public_churn_by_contract.png", dpi=160)
plt.close(figure)

internet = (source.groupby("InternetService", as_index=False)
            .agg(customers=("customerID", "nunique"),
                 churned_customers=("ChurnFlag", "sum"),
                 average_monthly_charges=("MonthlyCharges", "mean")))
internet["customer_churn_pct"] = internet["churned_customers"] / internet["customers"] * 100
internet.to_csv(PROCESSED / "real_churn_by_internet_service.csv", index=False)

payment = (source.groupby("PaymentMethod", as_index=False)
           .agg(customers=("customerID", "nunique"),
                churned_customers=("ChurnFlag", "sum"),
                average_monthly_charges=("MonthlyCharges", "mean")))
payment["customer_churn_pct"] = payment["churned_customers"] / payment["customers"] * 100
payment.to_csv(PROCESSED / "real_churn_by_payment_method.csv", index=False)

print(quality.to_string(index=False))
print("\nOVERVIEW")
print(overview.to_string(index=False))
print("\nWrote real public churn analysis outputs.")
