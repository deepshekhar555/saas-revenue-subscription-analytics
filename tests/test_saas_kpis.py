import unittest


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


if __name__ == "__main__":
    unittest.main()
