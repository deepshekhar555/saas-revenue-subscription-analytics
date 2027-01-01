# SaaS Revenue and Subscription Analytics

Internship Project 2 for Qveto Technologies. This repository analyzes recurring revenue, subscription movements, customer retention, churn, and acquisition efficiency where the source data supports those measures.

## Data status

The workspace has no approved production SaaS source dataset. `src/generate_demo_data.py` creates clearly labeled synthetic data for pipeline development and demonstration. It contains 50,000 synthetic customers and 437,158 subscription snapshots across January 2025 to June 2026. Synthetic findings must not be presented as real business conclusions.

No NASA or ISRO files are available in this workspace and those datasets do not provide customer subscription, billing, or acquisition data. They should not be mixed into this SaaS project as substitute source records.

## Repository structure

- `data/raw/`: unchanged source or synthetic input files
- `data/interim/`: cleaned intermediate tables
- `data/processed/`: final analytical tables
- `notebooks/`: numbered exploratory and analytical notebooks
- `src/`: reusable scripts
- `sql/`: PostgreSQL or SQLite analysis queries
- `reports/figures/`: generated charts
- `reports/`: final analysis report and presentation

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/run_project_pipeline.py
```

The pipeline regenerates synthetic inputs and all available processed tables,
model metrics, dashboard CSV exports, the standalone dashboard, and the PBIP demo,
then runs tests.
The installed Power BI project is a PBIP demo; use the standalone HTML export as the
verified dashboard deliverable. Open `reports/dashboard.html` in a browser.

## Core metric rules

- MRR is recurring subscription revenue normalized to a monthly value.
- Annual plans are divided by 12; taxes, refunds, and one-time fees are excluded unless separately approved.
- Customer churn = customers lost during the period / customers at the start of the period.
- Revenue churn = recurring revenue lost from churned customers / starting MRR. Contraction is reported separately and not included unless the definition says otherwise.
- Production CAC and LTV require attributable marketing spend and defensible customer revenue history; demo outputs are separately labeled proxies.

## Known assumptions

- Demo reporting uses month-end status snapshots.
- Demo customer IDs are synthetic and unique.
- Synthetic data uses USD consistently, while production FX conversion is handled only by the production adapter.
- Synthetic data includes simulated lifecycle events and marketing spend, not observed customer behavior.
- CAC and LTV outputs are demo proxies; LTV is observed synthetic MRR history times synthetic gross margin, not lifetime value or a forecast.
- The public Telco dataset is a single churn snapshot and does not support SaaS MRR, CAC, or LTV.

## Analytical limitations

Do not infer causation from correlation, remove unusual records without documentation, or fabricate unavailable fields. Sample sizes and missing data must be shown with all segment comparisons.

## Deliverables checklist

- [x] Source-data inventory and data dictionary
- [x] Data-quality audit for synthetic and public data
- [x] Cleaned interim datasets
- [x] Validated monthly KPI tables
- [x] MRR movement and revenue-bridge analysis
- [x] SQL and Python calculation scripts
- [x] Cohort retention analysis
- [x] Synthetic CAC/LTV proxy with explicit limitations
- [x] Real public customer-churn analysis and segment comparisons
- [x] Logistic regression and KNN churn-model validation
- [x] Power BI-ready CSV exports and DAX handoff
- [x] Interactive standalone accessible dashboard export (verified deliverable)
- [x] Synthetic CAC and contribution-proxy LTV outputs
- [x] Final analytical report
- [x] Final presentation outline
- [x] Production SaaS source templates and strict validation adapter
- [x] Production MRR, movement, CAC, and LTV calculation engine
- [ ] Replace templates with approved production billing/export files
- [ ] Execute production calculations with approved Stripe records
- [ ] Native `.pbix` publication and Desktop validation (PBIP is a demo source project; standalone HTML export satisfies the accessible-export option)

## Production-source status

The public Telco dataset is a real, cross-sectional customer-churn source. It is **not** an
SaaS billing ledger and must not be used as evidence of SaaS MRR, CAC, or LTV.

The synthetic subscription snapshots demonstrate SaaS KPI and dashboard behavior only.
No approved Stripe exports or production marketing-spend records are included. A strict
adapter rejects missing/invalid source files instead of creating fabricated production
results.

## Report checks

`tests/test_report_consistency.py` checks that the report and slides match the latest MRR, customer count, snapshot count and chart files.
