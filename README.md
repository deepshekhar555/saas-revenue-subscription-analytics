# SaaS Revenue and Subscription Analytics

Internship Project 2 for Qveto Technologies. This repository analyzes recurring revenue, subscription movements, customer retention, churn, and acquisition efficiency where the source data supports those measures.

## Data status

The workspace currently has no real source dataset. `src/generate_demo_data.py` creates clearly labeled synthetic CSV data for pipeline development and demonstration. Synthetic findings must not be presented as real business conclusions. Replace it with the approved source tables and update the scripts before final analysis.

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

- [ ] Source-data inventory and data dictionary
- [ ] Data-quality report
- [ ] Validated monthly KPI tables
- [ ] Subscription movement analysis
- [ ] Cohort retention analysis
- [ ] CAC/LTV or documented why unsupported
- [ ] Power BI dashboard or accessible export
- [ ] Final revenue report
- [ ] Short presentation
