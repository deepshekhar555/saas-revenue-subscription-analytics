# Source and Dataset Inventory

| Item | Status | Location | Record count | Purpose |
|---|---|---|---:|---|
| Synthetic customers | Demo/synthetic | `data/raw/demo_customers.csv` | 50,000 | Customer dimensions and acquisition channels |
| Synthetic subscription snapshots | Demo/synthetic | `data/raw/demo_subscriptions.csv` | 437,158 | MRR and lifecycle analysis |
| Synthetic subscription events | Demo/synthetic | `data/raw/demo_subscription_events.csv` | 60,697 | Simulated lifecycle events |
| Synthetic marketing spend | Demo/synthetic | `data/raw/demo_marketing_spend.csv` | 72 | Demonstration CAC only |
| Public Telco churn | Real public source | `data/raw/public_telco_customer_churn.csv` | 7,043 | Customer-churn benchmark and segment analysis |
| Requirements PDF | Reference only | `Data Analyst.pdf` | 14 pages | Project metrics and deliverable rules |
| Internship SOP PDF | Reference only | `Qveto Technologies Intern Project Rules and Regulations.pdf` | 6 pages | Submission and GitHub rules |

No approved production SaaS customer, billing, payment, event, or marketing-spend dataset is present. The synthetic and public findings must not be presented as real SaaS performance.

## Synthetic demo fields

Customer and subscription IDs, plan, billing interval, recurring price, start date,
month snapshot, status, acquisition channel, country, simulated event type, spend,
and synthetic gross margin. Synthetic monthly prices and spend are in USD.

## Production and public-source limitations

No approved production SaaS records are supplied. The public Telco source is a
cross-sectional churn snapshot and lacks SaaS subscription events, acquisition
spend, currencies and exchange rates, refunds, tax treatment, and contribution
margin history. Production CAC/LTV and SaaS MRR cannot be inferred from it.
