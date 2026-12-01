-- PostgreSQL customer cohort retention.
WITH active AS (
    SELECT DISTINCT
        customer_id,
        date_trunc('month', snapshot_month)::date AS snapshot_month
    FROM subscriptions_cleaned
    WHERE lower(status) = 'active'
),
cohort AS (
    SELECT
        customer_id,
        MIN(snapshot_month) AS cohort_month
    FROM active
    GROUP BY customer_id
),
cohort_activity AS (
    SELECT
        c.cohort_month,
        ((date_part('year', a.snapshot_month) - date_part('year', c.cohort_month)) * 12
         + date_part('month', a.snapshot_month) - date_part('month', c.cohort_month))::integer AS cohort_age,
        COUNT(DISTINCT c.customer_id) AS retained_customers
    FROM active a
    JOIN cohort c ON c.customer_id = a.customer_id
    GROUP BY c.cohort_month, cohort_age
)
SELECT * FROM cohort_activity
ORDER BY cohort_month, cohort_age;
