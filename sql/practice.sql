SELECT
    month(timestamp_local) AS month_number,
    round(avg(generation_credit_per_kwh + delivery_credit_per_kwh), 4) AS avg_credit
FROM export_credit_hourly
WHERE vintage = 2026
  AND year(timestamp_local) = 2026
GROUP BY month_number
ORDER BY month_number;
