from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
REPORT = ROOT / "reports"

kpis = pd.read_csv(PROCESSED / "monthly_saas_kpis.csv", parse_dates=["reporting_month"])
bridge = pd.read_csv(PROCESSED / "mrr_revenue_bridge.csv", parse_dates=["reporting_month"])
segments = pd.read_csv(PROCESSED / "monthly_segment_kpis.csv", parse_dates=["snapshot_month"])
cohorts = pd.read_csv(PROCESSED / "cohort_retention.csv", parse_dates=["cohort_month"])

kpis["reporting_month"] = kpis.reporting_month.dt.strftime("%Y-%m-%d")
bridge["reporting_month"] = bridge.reporting_month.dt.strftime("%Y-%m-%d")
segments["snapshot_month"] = segments.snapshot_month.dt.strftime("%Y-%m-%d")
cohorts["cohort_month"] = cohorts.cohort_month.dt.strftime("%Y-%m-%d")

kpis.to_csv(REPORT / "power_bi_kpis.csv", index=False)
bridge.to_csv(REPORT / "power_bi_mrr_bridge.csv", index=False)
segments.to_csv(REPORT / "power_bi_segments.csv", index=False)
cohorts.to_csv(REPORT / "power_bi_cohorts.csv", index=False)

print("Wrote 4 dashboard-ready CSV exports.")
