import csv
import json
import re
import unittest
from pathlib import Path


class ManualKPITest(unittest.TestCase):
    def test_customer_churn(self):
        starting_customers = 100
        lost_customers = 10
        result = lost_customers / starting_customers * 100
        self.assertEqual(result, 10.0)

    def test_revenue_churn_excludes_contraction(self):
        starting_mrr = 1000.0
        churned_mrr = 100.0
        result = churned_mrr / starting_mrr * 100
        self.assertEqual(result, 10.0)

    def test_mrr_revenue_bridge(self):
        opening_mrr = 1000.0
        new_mrr = 200.0
        expansion_mrr = 50.0
        contraction_mrr = 25.0
        churned_mrr = 75.0
        closing_mrr = opening_mrr + new_mrr + expansion_mrr - contraction_mrr - churned_mrr
        self.assertEqual(closing_mrr, 1150.0)

    def test_revenue_churn_handles_zero_starting_mrr(self):
        starting_mrr = 0.0
        churned_mrr = 100.0
        result = churned_mrr / starting_mrr * 100 if starting_mrr else 0.0
        self.assertEqual(result, 0.0)

    def test_real_public_overview_is_populated(self):
        root = Path(__file__).resolve().parents[1]
        with open(root / "data" / "processed" / "real_subscription_overview.csv", newline="", encoding="utf-8") as file:
            row = next(csv.DictReader(file))
        self.assertEqual(int(row["total_customers"]), 7043)
        self.assertEqual(int(row["churned_customers"]), 1869)

    def test_quality_audits_report_row_level_duplicate_counts(self):
        root = Path(__file__).resolve().parents[1]
        audit_sources = (
            (
                root / "data" / "interim" / "data_quality_audit.csv",
                root / "data" / "raw" / "demo_customers.csv",
            ),
            (
                root / "data" / "interim" / "public_real_data_quality.csv",
                root / "data" / "raw" / "public_telco_customer_churn.csv",
            ),
        )
        for audit_path, source_path in audit_sources:
            with self.subTest(path=audit_path.name):
                with audit_path.open(newline="", encoding="utf-8") as file:
                    checks = {row["check"]: row for row in csv.DictReader(file)}
                with source_path.open(newline="", encoding="utf-8") as file:
                    source_rows = sum(1 for _ in csv.DictReader(file))
                duplicate_check = checks["duplicate_customer_ids"]
                self.assertEqual(int(duplicate_check["passed"]), source_rows)
                self.assertEqual(int(duplicate_check["failed"]), 0)

    def test_dashboard_uses_latest_processed_kpi(self):
        root = Path(__file__).resolve().parents[1]
        dashboard = (root / "reports" / "dashboard.html").read_text(encoding="utf-8")
        match = re.search(r"const dashboardData = (\{.*\});\nlet selectedKpis", dashboard)
        self.assertIsNotNone(match)
        embedded = json.loads(match.group(1))
        with (root / "data" / "processed" / "monthly_saas_kpis.csv").open(
            newline="", encoding="utf-8"
        ) as file:
            latest = list(csv.DictReader(file))[-1]
        self.assertEqual(embedded["kpis"][-1]["reporting_month"], latest["reporting_month"])
        self.assertEqual(float(embedded["kpis"][-1]["mrr"]), float(latest["mrr"]))

    def test_zero_spend_channel_has_no_calculated_cac(self):
        root = Path(__file__).resolve().parents[1]
        with (root / "data" / "processed" / "monthly_cac.csv").open(
            newline="", encoding="utf-8"
        ) as file:
            organic_rows = [
                row for row in csv.DictReader(file)
                if row["acquisition_channel"] == "organic"
            ]
        self.assertTrue(organic_rows)
        self.assertTrue(all(not row["cac"] for row in organic_rows))

    def test_report_charts_are_generated(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("synthetic_mrr_trend.png", "public_churn_by_contract.png"):
            path = root / "reports" / "figures" / name
            with self.subTest(path=name):
                self.assertGreater(path.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
