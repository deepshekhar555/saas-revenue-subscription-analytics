import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def load_production_metrics_module():
    path = ROOT / "src" / "calculate_production_saas_metrics.py"
    spec = importlib.util.spec_from_file_location("production_metrics", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProductionAdapterTest(unittest.TestCase):
    def test_four_production_templates_exist(self):
        raw = ROOT / "data" / "raw"
        names = [
            "customers_template.csv",
            "subscriptions_template.csv",
            "subscription_events_template.csv",
            "marketing_spend_template.csv",
        ]
        self.assertTrue(all((raw / name).exists() for name in names))

    def test_subscription_template_contains_fx_and_mrr_fields(self):
        header = (ROOT / "data" / "raw" / "subscriptions_template.csv").read_text().strip().splitlines()[0]
        for field in ["recurring_price", "billing_interval", "discount_pct", "fx_to_usd"]:
            self.assertIn(field, header)

    def test_subscription_events_and_marketing_templates_include_fx(self):
        for name in ["subscription_events_template.csv", "marketing_spend_template.csv"]:
            header = (ROOT / "data" / "raw" / name).read_text().strip().splitlines()[0]
            self.assertIn("fx_to_usd", header)

    def test_production_metrics_reconcile_annual_monthly_churn_and_cac(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "data" / "raw"
            raw.mkdir(parents=True)
            script_dir = root / "src"
            script_dir.mkdir()
            shutil.copy2(ROOT / "src" / "calculate_production_saas_metrics.py", script_dir)

            pd.DataFrame([
                ["C1", "paid_search", "US", "USD", 0.8, "active", "2026-01-01"],
                ["C2", "paid_search", "US", "USD", 0.8, "canceled", "2026-01-15"],
                ["C3", "paid_search", "US", "USD", 0.8, "active", "2026-02-01"],
            ], columns=[
                "customer_id", "acquisition_channel", "country", "currency",
                "gross_margin_pct", "customer_status", "first_paid_date",
            ]).to_csv(raw / "customers.csv", index=False)
            pd.DataFrame([
                ["S1", "C1", "Annual", "annual", "USD", 1440, 0, 0, 0, "active", "2026-01-01", "", 1],
                ["S2", "C2", "Monthly", "monthly", "USD", 50, 0, 0, 0, "canceled", "2026-01-15", "2026-02-15", 1],
                ["S3", "C3", "Monthly", "monthly", "EUR", 200, 0, 0, 0, "active", "2026-02-01", "", 1.1],
            ], columns=[
                "subscription_id", "customer_id", "plan", "billing_interval", "currency",
                "recurring_price", "discount_pct", "tax_amount", "refund_amount", "status",
                "start_date", "end_date", "fx_to_usd",
            ]).to_csv(raw / "subscriptions.csv", index=False)
            pd.DataFrame([
                ["E1", "S1", "C1", "new", "2026-01-01", 0, 100, "USD", 1, ""],
                ["E2", "S2", "C2", "new", "2026-01-15", 0, 50, "USD", 1, ""],
                ["E3", "S1", "C1", "upgrade", "2026-02-01", 100, 120, "USD", 1, ""],
                ["E4", "S2", "C2", "cancellation", "2026-02-15", 50, 0, "USD", 1, "requested"],
                ["E5", "S3", "C3", "new", "2026-02-01", 0, 200, "EUR", 1.1, ""],
            ], columns=[
                "event_id", "subscription_id", "customer_id", "event_type", "event_date",
                "old_monthly_value", "new_monthly_value", "currency", "fx_to_usd",
                "cancellation_reason",
            ]).to_csv(raw / "subscription_events.csv", index=False)
            pd.DataFrame([
                ["2026-01-01", "paid_search", "USD", 1000, 1],
                ["2026-02-01", "paid_search", "USD", 500, 1],
            ], columns=[
                "month", "acquisition_channel", "currency", "marketing_spend", "fx_to_usd",
            ]).to_csv(raw / "marketing_spend.csv", index=False)

            result = subprocess.run(
                [sys.executable, str(script_dir / "calculate_production_saas_metrics.py")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            kpis = pd.read_csv(root / "data" / "processed" / "production_monthly_saas_kpis.csv")
            jan = kpis.loc[kpis.reporting_month.eq("2026-01-01")].iloc[0]
            feb = kpis.loc[kpis.reporting_month.eq("2026-02-01")].iloc[0]
            self.assertEqual(jan.closing_mrr, 150)
            self.assertEqual(feb.new_mrr, 220)
            self.assertEqual(feb.expansion_mrr, 20)
            self.assertEqual(feb.churned_mrr, 50)
            self.assertEqual(feb.closing_mrr, 340)
            self.assertEqual(feb.lost_customers, 1)
            self.assertEqual(feb.customer_churn_rate, 0.5)
            self.assertAlmostEqual(feb.revenue_churn_rate, 50 / 150, places=5)

            cac = pd.read_csv(root / "data" / "processed" / "production_cac_by_channel.csv")
            self.assertTrue(cac.cac_usd.eq(500).all())
            reconciliation = pd.read_csv(
                root / "data" / "processed" / "production_source_reconciliation.csv"
            )
            self.assertEqual(reconciliation.iloc[0].status, "reconciled")

    def test_production_metrics_reject_infinite_numeric_values(self):
        module = load_production_metrics_module()
        frame = pd.DataFrame({"fx_to_usd": [1.0, float("inf")]})
        with self.assertRaisesRegex(SystemExit, "finite numeric values"):
            module.require_finite(frame, ["fx_to_usd"], "subscriptions")


if __name__ == "__main__":
    unittest.main()
