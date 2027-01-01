"""Refresh embedded datasets in the standalone HTML dashboard."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TEMPLATE = ROOT / "reports" / "dashboard.html"
DATA_ASSIGNMENT = re.compile(r"^const dashboardData = (?:__DASHBOARD_DATA__|\{.*\});$", re.MULTILINE)


def records(path: Path, date_columns: tuple[str, ...] = ()) -> list[dict[str, Any]]:
    frame = pd.read_csv(path)
    for column in date_columns:
        frame[column] = pd.to_datetime(frame[column]).dt.strftime("%Y-%m-%d")
    frame = frame.astype(object).where(pd.notna(frame), None)
    return frame.to_dict(orient="records")


def main() -> None:
    html = TEMPLATE.read_text(encoding="utf-8")
    if len(DATA_ASSIGNMENT.findall(html)) != 1:
        raise ValueError(f"Expected exactly one dashboard data assignment in {TEMPLATE}")
    html, updated = re.subn(
        r"Static snapshot · \d{4}-\d{2}-\d{2}",
        f"Static snapshot · {date.today().isoformat()}",
        html,
        count=1,
    )
    if updated != 1:
        raise ValueError(f"Expected exactly one dashboard refresh date in {TEMPLATE}")

    data = {
        "kpis": records(PROCESSED / "monthly_saas_kpis.csv", ("reporting_month",)),
        "cohorts": records(PROCESSED / "cohort_retention.csv", ("cohort_month",)),
        "contract": records(PROCESSED / "real_churn_by_contract.csv"),
        "internet": records(PROCESSED / "real_churn_by_internet_service.csv"),
        "payment": records(PROCESSED / "real_churn_by_payment_method.csv"),
        "overview": records(PROCESSED / "real_subscription_overview.csv")[0],
        "models": records(PROCESSED / "churn_model_comparison.csv"),
        "cac": records(PROCESSED / "monthly_cac.csv", ("month", "acquisition_month")),
        "ltv": records(PROCESSED / "ltv_by_channel.csv"),
    }

    serialized = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    html = DATA_ASSIGNMENT.sub(f"const dashboardData = {serialized};", html, count=1)
    TEMPLATE.write_text(html, encoding="utf-8")
    print(f"Refreshed {TEMPLATE.relative_to(ROOT)} from processed analytics outputs.")


if __name__ == "__main__":
    main()
