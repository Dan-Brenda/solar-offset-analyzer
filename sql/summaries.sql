-- The queries behind docs/findings.md.
-- Run with: .\.venv\Scripts\python.exe scripts\run_sql.py sql\summaries.sql

-- Q1a. Yearly bill with no solar, by rate.
SELECT 'Q1a' AS query, rate,
       round(sum(kwh)) AS kwh,
       round(sum(energy_charges), 2) AS energy,
       round(sum(baseline_credit), 2) AS baseline_credit,
       round(sum(fixed_charges), 2) AS fixed,
       round(sum(franchise_fee), 2) AS city_fee,
       round(sum(total), 2) AS total
FROM bill_monthly
WHERE scenario = 'no solar'
GROUP BY rate
ORDER BY total DESC;

-- Q1b. The same bills by month.
SELECT 'Q1b' AS query, month,
       round(sum(kwh) FILTER (WHERE rate = 'TOU-DR1')) AS kwh,
       round(sum(total) FILTER (WHERE rate = 'TOU-DR1'), 2) AS tou_dr1,
       round(sum(total) FILTER (WHERE rate = 'EV-TOU-5'), 2) AS ev_tou_5
FROM bill_monthly
WHERE scenario = 'no solar'
GROUP BY month
ORDER BY month;

-- Q1c. Energy charges by time-of-use period, before the baseline credit,
-- fixed charge and city fee.
SELECT 'Q1c' AS query, rate, line AS period,
       round(sum(quantity)) AS kwh,
       round(sum(amount), 2) AS energy,
       round(100 * sum(amount) / sum(sum(amount)) OVER (PARTITION BY rate)) AS percent
FROM bill_lines
WHERE scenario = 'no solar'
  AND line IN ('on_peak', 'off_peak', 'super_off_peak')
GROUP BY rate, line
ORDER BY rate DESC, energy DESC;

-- Q2a. Where the solar goes.
SELECT 'Q2a' AS query, scenario,
       round(sum(kwh_produced)) AS made,
       round(sum(self_used)) AS used_at_home,
       round(sum(exported)) AS exported,
       round(sum(imported)) AS imported,
       round(100 * sum(self_used) / sum(kwh_produced)) AS percent_used_at_home
FROM flows_hourly
GROUP BY scenario;

-- Q2b. What the exports earned.
WITH exports AS (
    SELECT scenario, sum(exported) AS kwh FROM flows_hourly GROUP BY scenario
)
SELECT 'Q2b' AS query, l.scenario,
       round(any_value(x.kwh)) AS exported_kwh,
       round(sum(l.earned), 2) AS credits_earned,
       round(sum(l.used), 2) AS credits_used,
       round(sum(l.earned) / any_value(x.kwh), 4) AS credit_per_kwh
FROM credit_ledger AS l
JOIN exports AS x USING (scenario)
GROUP BY l.scenario;

-- Q2c. The rate switch and the solar, shown separately. Dollars include the
-- 5.78% city fee.
WITH years AS (
    SELECT sum(total) FILTER (WHERE scenario = 'no solar' AND rate = 'TOU-DR1') AS before,
           sum(total) FILTER (WHERE scenario = 'no solar' AND rate = 'EV-TOU-5') AS switched,
           sum(total) FILTER (WHERE scenario = 'solar 5 kW') AS after,
           -1.0578 * sum(export_credits) FILTER (WHERE scenario = 'solar 5 kW') AS from_exports
    FROM bill_monthly
)
SELECT 'Q2c' AS query,
       round(before, 2) AS before,
       round(before - switched, 2) AS rate_switch_saves,
       round(switched - after, 2) AS solar_saves,
       round(from_exports, 2) AS of_which_exports,
       round(switched - after - from_exports, 2) AS of_which_used_at_home,
       round(after, 2) AS after
FROM years;

-- Q6a. The shortcut, worked out again in SQL, against the model.
WITH solar AS (
    SELECT sum(kwh_produced) AS made FROM flows_hourly WHERE scenario = 'solar 5 kW'
)
SELECT 'Q6a' AS query, method,
       round(made * self_use_share * price_per_kwh
             + made * (1 - self_use_share) * export_price_per_kwh, 2) AS shortcut,
       model_solar_only,
       round(100 * (savings / model_solar_only - 1)) AS percent_off_solar_only,
       model_total,
       round(100 * (savings / model_total - 1)) AS percent_off_total
FROM method_gap, solar
ORDER BY method;

-- Q6b. Why the average-bill shortcut differs, one swap at a time.
SELECT 'Q6b' AS query, step,
       round(shortcut_value, 3) AS shortcut_value,
       round(model_value, 3) AS model_value,
       round(change, 2) AS change,
       round(savings, 2) AS savings
FROM gap_steps;

-- Q7. What if?
SELECT 'Q7' AS query, "case", before, after_solar, solar_saves, total_saves,
       credits_earned, credits_left_over
FROM sensitivity;
