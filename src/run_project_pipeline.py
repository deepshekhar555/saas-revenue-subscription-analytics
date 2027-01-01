"""Run the complete available SaaS analytics pipeline without production sources."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

STEPS = [
    "src/generate_demo_data.py",
    "src/build_saas_analytics.py",
    "src/calculate_acquisition_efficiency.py",
    "src/analyze_real_subscription_churn.py",
    "src/train_churn_models.py",
    "src/build_standalone_dashboard.py",
    "src/build_dashboard_export.py",
    "src/export_real_dashboard_data.py",
    "src/build_power_bi_project.py",
]


def main() -> None:
    for relative_path in STEPS:
        print(f"\n>>> Running {relative_path}")
        arguments = [sys.executable, str(ROOT / relative_path)]
        if relative_path == "src/build_power_bi_project.py":
            arguments.append("--replace")
        subprocess.run(arguments, cwd=ROOT, check=True)

    print("\n>>> Running tests")
    subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=ROOT,
        check=True,
    )


if __name__ == "__main__":
    main()
