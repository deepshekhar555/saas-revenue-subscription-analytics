-- PostgreSQL-compatible customer-churn rates for the public Telco snapshot.
-- MonthlyCharges is a charge proxy, not MRR.

SELECT
    "Contract",
    COUNT(*) AS customers,
    SUM(CASE WHEN "Churn" = 'Yes' THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(
        100.0 * SUM(CASE WHEN "Churn" = 'Yes' THEN 1 ELSE 0 END) / COUNT(*),
        4
    ) AS customer_churn_pct
FROM public_telco_cleaned
GROUP BY "Contract"
ORDER BY customer_churn_pct DESC;
