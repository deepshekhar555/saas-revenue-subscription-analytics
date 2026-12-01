-- Month-end active-subscription MRR by plan and acquisition channel.
-- PostgreSQL syntax; adapt table names for the actual source database.

WITH active AS (
    SELECT
        date_trunc('month', snapshot_month)::date AS reporting_month,
        customer_id,
        subscription_id,
        plan,
        acquisition_channel,
        SUM(monthly_price) AS subscription_mrr
    FROM subscriptions_cleaned
    WHERE lower(status) = 'active'
    GROUP BY 1, 2, 3, 4, 5
)
SELECT
    reporting_month,
    plan,
    acquisition_channel,
    COUNT(DISTINCT customer_id) AS active_customers,
    COUNT(DISTINCT subscription_id) AS active_subscriptions,
    ROUND(SUM(subscription_mrr)::numeric, 2) AS mrr
FROM active
GROUP BY reporting_month, plan, acquisition_channel
ORDER BY reporting_month, plan, acquisition_channel;
