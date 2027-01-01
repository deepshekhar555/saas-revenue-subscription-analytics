from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

INTERNAL_DELIVERABLES = {
    "README": "README.md",
    "requirements": "requirements.txt",
    "source inventory": "reports/source_inventory.md",
    "data quality audit": "data/interim/data_quality_audit.csv",
    "cleaned interim dataset": "data/interim/subscriptions_cleaned.csv",
    "monthly KPI table": "data/processed/monthly_saas_kpis.csv",
    "MRR bridge": "data/processed/mrr_revenue_bridge.csv",
    "cohort retention": "data/processed/cohort_retention.csv",
    "metric dictionary": "reports/metric_dictionary.md",
    "SQL monthly KPIs": "sql/monthly_saas_kpis.sql",
    "SQL cohort retention": "sql/cohort_retention.sql",
    "Python pipeline": "src/run_project_pipeline.py",
    "production adapter": "src/calculate_production_saas_metrics.py",
    "accessible dashboard": "reports/dashboard.html",
    "final analytical report": "reports/final_analytical_report.md",
    "final presentation": "reports/final_presentation.md",
    "production source completion": "reports/production_source_completion.md",
    "unit tests": "tests/test_saas_kpis.py",
}

EXTERNAL_BLOCKERS = {
    "approved production billing/export": [
        "data/raw/customers.csv",
        "data/raw/subscriptions.csv",
        "data/raw/subscription_events.csv",
        "data/raw/marketing_spend.csv",
    ],
    "native Power BI Desktop validation": [
        "reports/powerbi/SaaS_Revenue_Analytics.pbix",
    ],
}


def main():
    missing = [
        label
        for label, relative_path in INTERNAL_DELIVERABLES.items()
        if not (ROOT / relative_path).is_file()
    ]
    print("INTERNAL DELIVERABLES")
    if missing:
        print("Missing:")
        for label in missing:
            print(f"- {label}: {INTERNAL_DELIVERABLES[label]}")
    else:
        print("All checked internal deliverables are present.")

    print("\nEXTERNAL BLOCKERS")
    for label, paths in EXTERNAL_BLOCKERS.items():
        present = [path for path in paths if (ROOT / path).is_file()]
        if present:
            print(f"- {label}: present")
        else:
            print(f"- {label}: blocked - required external source/environment is absent")
            for path in paths:
                print(f"  - {path}")

    if missing:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
