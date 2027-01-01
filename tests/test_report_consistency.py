"""Check that the written reports match the data files."""
import csv
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ["reports/final_analytical_report.md", "reports/final_presentation.md"]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class ReportConsistencyTest(unittest.TestCase):
    def test_latest_mrr_and_customers_match_kpi_file(self):
        with (ROOT / "data/processed/monthly_saas_kpis.csv").open(newline="", encoding="utf-8") as file:
            latest = max(csv.DictReader(file), key=lambda row: row["reporting_month"])
        mrr = f"${float(latest['mrr']):,.2f}"
        customers = f"{int(latest['active_customers']):,}"
        for name in REPORTS:
            self.assertIn(mrr, read(name), name)
            self.assertIn(customers, read(name), name)

    def test_snapshot_count_matches_raw_file(self):
        with (ROOT / "data/raw/demo_subscriptions.csv").open(newline="", encoding="utf-8") as file:
            count = f"{sum(1 for _ in csv.reader(file)) - 1:,}"
        for name in ["README.md", *REPORTS]:
            self.assertIn(count, read(name), name)

    def test_report_images_exist(self):
        for name in REPORTS:
            for link in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", read(name)):
                self.assertTrue((ROOT / name).parent.joinpath(link).is_file(), link)


if __name__ == "__main__":
    unittest.main()
