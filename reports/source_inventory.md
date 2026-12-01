# Source and Dataset Inventory

| Item | Status | Location | Record count | Purpose |
|---|---|---|---:|---|
| Synthetic customers | Demo/synthetic | `data/raw/demo_customers.csv` | 50,000 | Customer dimensions and acquisition channels |
| Synthetic subscription snapshots | Demo/synthetic | `data/raw/demo_subscriptions.csv` | 440,789 | MRR and lifecycle analysis |
| Requirements PDF | Reference only | `Data Analyst.pdf` | 14 pages | Project metrics and deliverable rules |
| Internship SOP PDF | Reference only | `Qveto Technologies Intern Project Rules and Regulations.pdf` | 6 pages | Submission and GitHub rules |

No real customer, billing, payment, marketing-spend, or NASA/ISRO dataset is present. The current business findings are illustrative and must not be presented as real SaaS performance.

## Supported fields

Customer ID, subscription ID, plan, billing interval, recurring price, start date, month snapshot, status, acquisition channel, and country.

## Unsupported fields

Refunds, taxes, upgrade/downgrade event history, cancellations reason, trial conversion, acquisition spend, payment events, and customer margin history are absent. Expansion/contraction MRR and CAC/LTV are therefore either synthetic approximations or explicitly unsupported.
