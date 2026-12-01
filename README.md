# SaaS Revenue and Subscription Analytics

Internship Project 2 for Qveto Technologies. This repository analyzes recurring revenue, subscription movements, customer retention, churn, and acquisition efficiency where the source data supports those measures.

## Data status

The workspace currently has no real SaaS source dataset. `src/generate_demo_data.py` creates clearly labeled synthetic CSV data for pipeline development and demonstration. The demo contains 50,000 synthetic customers and 440,789 subscription snapshots across January 2025 to June 2026. Synthetic findings must not be presented as real business conclusions.

Run the complete analytics pipeline with:

```powershell
python src/generate_demo_data.py
python src/build_saas_analytics.py
python -m unittest discover -s tests -v
```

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
python src/generate_demo_data.py
python src/ingest_and_audit.py
```

## Core metric rules

- MRR is recurring subscription revenue normalized to a monthly value.
- Annual plans are divided by 12; taxes, refunds, and one-time fees are excluded unless separately approved.
- Customer churn = customers lost during the period / customers at the start of the period.
- Revenue churn = recurring revenue lost from churned customers / starting MRR. Contraction is reported separately and not included unless the definition says otherwise.
- CAC and LTV are calculated only when marketing spend and defensible customer revenue history are available.

## Known assumptions

- Demo reporting uses month-end status snapshots.
- Demo customer IDs are synthetic and unique.
- Currency is assumed to be USD for the demo only.
- Cancellation fields, upgrade/downgrade events, refunds, and marketing spend are not complete in the demo data.

## Analytical limitations

Do not infer causation from correlation, remove unusual records without documentation, or fabricate unavailable fields. Sample sizes and missing data must be shown with all segment comparisons.

## Deliverables checklist

- [x] Source-data inventory and data dictionary
- [x] Data-quality report
- [x] Validated monthly KPI tables
- [x] Subscription movement analysis
- [x] Cohort retention analysis
- [x] Synthetic CAC/LTV proxy with explicit limitations
- [x] Real public customer-churn analysis and segment comparisons
- [x] Power BI-ready CSV exports
- [x] Final real-data analytical report
- [ ] Approved production SaaS billing/event source
- [ ] Production MRR movement, CAC, and LTV validation
- [ ] Power BI dashboard file or final dashboard export
- [ ] Short presentation
