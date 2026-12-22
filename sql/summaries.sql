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
WHERE scenario = 'solar 5 kW'
GROUP BY scenario;

-- Q2b. What the exports earned.
WITH exports AS (
    SELECT scenario, sum(exported) AS kwh FROM flows_hourly
    WHERE scenario = 'solar 5 kW' GROUP BY scenario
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

-- Q3a. Savings by system size. last_kw_saves is what the last kW added.
SELECT 'Q3a' AS query, size_kw,
       any_value(allowed) AS within_size_limit,
       round(sum(made) FILTER (WHERE NOT battery)) AS made,
       sum(saves) FILTER (WHERE NOT battery) AS solar_saves,
       sum(last_kw_saves) FILTER (WHERE NOT battery) AS last_kw_saves,
       sum(saves) FILTER (WHERE battery) AS with_battery_saves,
       sum(last_kw_saves) FILTER (WHERE battery) AS last_kw_with_battery,
       sum(battery_adds) AS battery_adds
FROM sizing
GROUP BY size_kw
ORDER BY size_kw;

-- Q3b. Why it falls: the share of each added kW that the home can use itself.
SELECT 'Q3b' AS query, size_kw,
       round(100 * (used_at_home - lag(used_at_home, 1, 0) OVER sizes)
             / (made - lag(made, 1, 0) OVER sizes)) AS percent_of_last_kw_used_at_home
FROM sizing
WHERE NOT battery
WINDOW sizes AS (ORDER BY size_kw)
ORDER BY size_kw;

-- Q3c. Sizes that send out more than they buy in a year. SDG&E takes back the
-- credits on that surplus and pays a different rate. The model leaves this out.
-- credits_on_surplus uses the home's own average credit, with the city fee.
SELECT 'Q3c' AS query, size_kw, battery,
       round(exported - imported) AS surplus_kwh,
       round(1.0578 * (exported - imported) * credits_used / exported) AS credits_on_surplus,
       round(saves) AS saves
FROM sizing
WHERE exported > imported
ORDER BY battery, size_kw;

-- Q4a. What the battery changes over the year.
SELECT 'Q4a' AS query, scenario,
       round(sum(charged)) AS charged,
       round(sum(discharged)) AS discharged,
       round(sum(exported)) AS exported,
       round(sum(imported)) AS bought,
       round(sum(imported) FILTER (WHERE hour(timestamp_local) BETWEEN 16 AND 20)) AS bought_4_to_9
FROM flows_hourly
GROUP BY scenario
ORDER BY scenario;

-- Q4b. What the battery saves each month.
SELECT 'Q4b' AS query, month,
       sum(total) FILTER (WHERE scenario = 'solar 5 kW') AS solar_only,
       sum(total) FILTER (WHERE scenario = 'solar 5 kW + battery') AS with_battery,
       round(sum(total) FILTER (WHERE scenario = 'solar 5 kW')
             - sum(total) FILTER (WHERE scenario = 'solar 5 kW + battery'), 2) AS battery_saves
FROM bill_monthly
GROUP BY month
ORDER BY month;

-- Q4c. Days the battery fills up.
WITH days AS (
    SELECT CAST(timestamp_local AS DATE) AS day, max(battery_soc) AS most
    FROM flows_hourly WHERE scenario = 'solar 5 kW + battery' GROUP BY day
)
SELECT 'Q4c' AS query,
       count(*) FILTER (WHERE most > 13.49) AS days_filled,
       count(*) AS days
FROM days;

-- Q4d. What the same battery adds for each of the 232 homes.
SELECT 'Q4d' AS query, count(*) AS homes,
       min(battery_adds) AS lowest,
       round(quantile_cont(battery_adds, 0.25), 2) AS lower_quarter,
       round(median(battery_adds), 2) AS middle,
       round(quantile_cont(battery_adds, 0.75), 2) AS upper_quarter,
       max(battery_adds) AS highest,
       round(100 * avg((battery_adds < (SELECT battery_adds FROM many_homes
                                        WHERE home_id = 98825))::INTEGER))
           AS percent_below_sample_home
FROM many_homes;

-- Q5a. Solar savings by time of day.
WITH parts AS (
    SELECT CASE WHEN hour < 10 THEN '1. before 10 a.m.'
                WHEN hour < 14 THEN '2. 10 a.m. to 2 p.m.'
                WHEN hour < 18 THEN '3. 2 to 6 p.m.'
                ELSE '4. after 6 p.m.' END AS part_of_day,
           made, home_value, export_value
    FROM timing_by_hour
)
SELECT 'Q5a' AS query, part_of_day,
       round(100 * sum(made) / sum(sum(made)) OVER ()) AS percent_of_solar,
       round(sum(home_value), 2) AS used_at_home,
       round(sum(export_value), 2) AS exports,
       round(100 * sum(home_value + export_value) / sum(sum(home_value + export_value)) OVER ())
           AS percent_of_savings
FROM parts
GROUP BY part_of_day
ORDER BY part_of_day;

-- Q5b. Solar savings by month, and what an exported kWh earned.
WITH hours AS (
    SELECT month(f.timestamp_local) AS month, f.exported,
           1.0578 * f.self_used * p.price_per_kwh AS home_value,
           f.exported * (e.generation_credit_per_kwh + e.delivery_credit_per_kwh) AS credit
    FROM flows_hourly AS f
    JOIN import_price_hourly AS p ON p.timestamp_utc = f.timestamp_utc AND p.rate = 'EV-TOU-5'
    JOIN export_credit_hourly AS e ON e.timestamp_utc = f.timestamp_utc AND e.vintage = 2026
    WHERE f.scenario = 'solar 5 kW'
)
SELECT 'Q5b' AS query, month,
       round(sum(home_value), 2) AS used_at_home,
       round(1.0578 * sum(credit), 2) AS exports,
       round(100 * sum(home_value + 1.0578 * credit)
             / sum(sum(home_value + 1.0578 * credit)) OVER ()) AS percent_of_savings,
       round(sum(exported)) AS exported_kwh,
       round(100 * sum(credit) / sum(exported), 1) AS cents_per_exported_kwh
FROM hours
GROUP BY month
ORDER BY month;

-- Q5c. Exports grouped by what they earned, before the city fee.
WITH hours AS (
    SELECT month(f.timestamp_local) AS month, f.exported,
           e.generation_credit_per_kwh + e.delivery_credit_per_kwh AS credit
    FROM flows_hourly AS f
    JOIN export_credit_hourly AS e ON e.timestamp_utc = f.timestamp_utc AND e.vintage = 2026
    WHERE f.scenario = 'solar 5 kW' AND f.exported > 0
)
SELECT 'Q5c' AS query,
       CASE WHEN credit < 0.01 THEN '1. under 1 cent'
            WHEN credit < 0.05 THEN '2. 1 to 5 cents'
            ELSE '3. 5 cents or more' END AS earned,
       round(sum(exported)) AS kwh,
       round(100 * sum(exported) / sum(sum(exported)) OVER ()) AS percent_of_exports,
       round(sum(exported * credit), 2) AS dollars,
       round(100 * sum(exported) FILTER (WHERE month IN (3, 4, 5, 6)) / sum(exported))
           AS percent_from_march_to_june
FROM hours
GROUP BY earned
ORDER BY earned;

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

-- Q6c. All matching homes: the shortcut against both ways to count savings.
WITH compared AS (
    SELECT 'total bill drop' AS measure, shortcut, model_total AS model FROM many_homes
    UNION ALL
    SELECT 'solar only', shortcut, model_solar_only FROM many_homes
)
SELECT 'Q6c' AS query, measure, count(*) AS homes,
       round(min(shortcut)) AS shortcut_low, round(max(shortcut)) AS shortcut_high,
       round(min(model)) AS model_low, round(max(model)) AS model_high,
       round(100 * median(shortcut / model - 1)) AS middle_percent_off,
       round(100 * min(shortcut / model - 1)) AS lowest_percent_off,
       round(100 * max(shortcut / model - 1)) AS highest_percent_off,
       round(100 * avg((abs(shortcut / model - 1) <= 0.10)::INTEGER)) AS percent_within_10
FROM compared
GROUP BY measure
ORDER BY measure DESC;

-- Q6d. Homes in four equal groups, from lowest to highest yearly use.
WITH grouped AS (
    SELECT *, ntile(4) OVER (ORDER BY kwh_used) AS use_group FROM many_homes
)
SELECT 'Q6d' AS query, use_group, count(*) AS homes,
       round(median(kwh_used)) AS kwh_used,
       round(100 * median(share_used_at_home)) AS percent_used_at_home,
       round(median(shortcut)) AS shortcut,
       round(median(model_total)) AS model_total,
       round(median(shortcut - model_total)) AS shortcut_minus_model
FROM grouped
GROUP BY use_group
ORDER BY use_group;

-- Q6e. Does it hold without the homes that use less than the solar makes?
SELECT 'Q6e' AS query, count(*) AS homes,
       round(min(shortcut)) AS shortcut_low, round(max(shortcut)) AS shortcut_high,
       round(min(model_total)) AS model_low, round(max(model_total)) AS model_high,
       round(100 * avg((abs(shortcut / model_total - 1) <= 0.10)::INTEGER)) AS percent_within_10
FROM many_homes
WHERE kwh_used >= (SELECT sum(kwh_produced) FROM solar_hourly WHERE system_kw = 5);

-- Q6f. Why homes differ: the lowest-use quarter against the highest-use quarter.
WITH grouped AS (
    SELECT *, ntile(4) OVER (ORDER BY kwh_used) AS use_group FROM many_homes
)
SELECT 'Q6f' AS query,
       CASE use_group WHEN 1 THEN 'lowest use' ELSE 'highest use' END AS homes,
       round(avg(kwh_used)) AS kwh_used,
       round(100 * avg(share_used_at_home)) AS percent_used_at_home,
       round(avg(model_solar_only)) AS from_solar,
       round(avg(model_total - model_solar_only)) AS from_rate_switch,
       round(avg(model_total)) AS total,
       round(avg(shortcut)) AS shortcut
FROM grouped
WHERE use_group IN (1, 4)
GROUP BY use_group
ORDER BY use_group;

-- Q6g. A better quick guess: a straight line from yearly kWh to savings.
-- It is fitted on every other home and tested only on the homes left out.
WITH numbered AS (
    SELECT *, row_number() OVER (ORDER BY home_id) % 2 AS is_test FROM many_homes
),
line AS (
    SELECT round(regr_intercept(model_total, kwh_used), 0) AS start,
           round(regr_slope(model_total, kwh_used), 3) AS per_kwh
    FROM numbered WHERE is_test = 0
)
SELECT 'Q6g' AS query, start, per_kwh, count(*) AS homes_tested,
       round(100 * avg((abs((start + per_kwh * kwh_used) / model_total - 1) <= 0.10)::INTEGER))
           AS better_guess_percent_within_10,
       round(100 * avg((abs(shortcut / model_total - 1) <= 0.10)::INTEGER))
           AS shortcut_percent_within_10,
       round(median(abs(start + per_kwh * kwh_used - model_total))) AS better_guess_middle_miss,
       round(median(abs(shortcut - model_total))) AS shortcut_middle_miss
FROM numbered, line
WHERE is_test = 1
GROUP BY start, per_kwh;
