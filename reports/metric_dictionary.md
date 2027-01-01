# SaaS Metric Dictionary

## MRR

Sum of normalized recurring monthly subscription revenue for active subscriptions at the reporting month-end.

## New MRR

Recurring monthly revenue from newly activated subscriptions in the reporting period.

## Expansion MRR

Recurring monthly revenue increase from upgrades or seat/usage increases for existing customers. Requires event history.

## Contraction MRR

Recurring monthly revenue decrease from downgrades or reduced seats. Reported separately from churned MRR.

## Churned MRR

Recurring monthly revenue lost because a customer subscription is cancelled in the reporting period.

## Customer churn rate

Customers lost during the period divided by customers active at the start of the period, multiplied by 100.

## Revenue churn rate

Churned MRR divided by starting MRR, multiplied by 100. Contraction is not included unless explicitly stated.

## Cohort retention

Share of a first-paid-subscription cohort that remains active in each subsequent month.

## CAC

Acquisition marketing spend divided by new attributed customers. Calculate only with traceable channel/spend data.

## LTV

Attributable customer revenue or contribution margin expected over the customer relationship. Requires adequate revenue history and explicit assumptions.

For the demo implementation, LTV is a contribution proxy: the sum of observed synthetic monthly recurring revenue multiplied by synthetic gross margin. It is not a forecast and should not be shown as a realized lifetime value.

## CAC

Monthly marketing spend by acquisition channel divided by new attributed customers in the same month and channel. The demo has synthetic marketing spend and customer acquisition-channel fields. CAC is left blank when no paid spend is recorded (as with the synthetic organic channel); this is not evidence that real organic acquisition has no cost.

## Revenue bridge

Opening MRR plus New MRR plus Expansion MRR minus Contraction MRR minus Churned MRR equals closing MRR. Reconciliation checks should fail if the bridge differs from the direct closing-MRR calculation.
