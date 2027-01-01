# Dashboard Handoff

## Deliverable

- Accessible standalone dashboard: `reports/dashboard.html`
- Local URL: `http://localhost:4173/reports/dashboard.html`
- Power BI-ready CSV exports are in `reports/`

Start a local static server from the repository root with:

```powershell
python -m http.server 4173
```

## Dashboard Pages

1. Overview: real customer KPIs and synthetic MRR.
2. Revenue Movement: opening MRR, additions, contractions, churn, and closing MRR.
3. Retention and Cohorts: synthetic customer retention and retained MRR.
4. Churn Segments: real churn by contract, internet service, and payment method.
5. Growth Efficiency: synthetic spend-weighted CAC and an observed contribution proxy by channel, both explicitly labeled as synthetic.

## Filters

- Real churn only.
- Synthetic SaaS only.
- Both datasets.
- 2025, 2026, or all-period period tabs.

## Refresh Process

1. Run the Python KPI pipeline.
2. Run the real-churn analysis and export scripts.
3. Import or update the CSV exports in Power BI or Tableau.
4. Validate totals against `data/processed/` files.

## Validation

Before final presentation, validate dashboard totals against the processed analytical tables and document the refresh date, metric definitions, source status, and limitations on the dashboard.

## Final export status

`reports/dashboard.html` is the accessible standalone export for the current workspace.
The PBIP project provides a demo Power BI source structure, but it should be run only
as clearly labeled synthetic/public benchmark content until approved production exports
and Desktop validation are available.
