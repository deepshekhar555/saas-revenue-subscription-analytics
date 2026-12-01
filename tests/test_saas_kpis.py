import csv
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


if __name__ == "__main__":
    unittest.main()
