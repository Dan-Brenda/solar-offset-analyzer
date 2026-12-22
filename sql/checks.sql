-- Data checks. Each row is one check, and every row must say PASS.
-- Run with: .\.venv\Scripts\python.exe scripts\run_checks.py

WITH all_hours AS (
    -- Stack the hour columns of every table so they share the same checks.
    SELECT 'export_credit_hourly' AS table_name,
           'vintage ' || vintage || ', ' || year(timestamp_local) AS slice,
           timestamp_utc, timestamp_local,
           generation_credit_per_kwh IS NULL OR delivery_credit_per_kwh IS NULL AS is_blank,
           generation_credit_per_kwh < 0 OR delivery_credit_per_kwh < 0 AS is_negative
    FROM export_credit_hourly
    UNION ALL
    SELECT 'import_price_hourly',
           rate || ', ' || year(timestamp_local),
           timestamp_utc, timestamp_local,
           price_per_kwh IS NULL OR nonbypassable_per_kwh IS NULL,
           price_per_kwh < 0
    FROM import_price_hourly
    UNION ALL
    SELECT 'load_hourly',
           'sample home, ' || year(timestamp_local),
           timestamp_utc, timestamp_local,
           kwh_used IS NULL,
           kwh_used < 0
    FROM load_hourly
    UNION ALL
    SELECT 'solar_hourly',
           system_kw::INTEGER || ' kW, ' || year(timestamp_local),
           timestamp_utc, timestamp_local,
           kwh_produced IS NULL,
           kwh_produced < 0
    FROM solar_hourly
),
counts AS (
    SELECT
        table_name,
        slice,
        count(*) AS row_count,
        count(DISTINCT timestamp_utc) AS hours,
        count(DISTINCT timestamp_local) AS clock_hours,
        date_diff('hour', min(timestamp_utc), max(timestamp_utc)) + 1 AS span,
        count(*) FILTER (WHERE is_blank) AS blanks,
        count(*) FILTER (WHERE is_negative) AS negatives
    FROM all_hours
    GROUP BY table_name, slice
),
prices AS (
    SELECT
        rate || ', ' || year(timestamp_local) AS slice,
        count(*) FILTER (WHERE tou_period = 'on_peak') AS on_peak_hours,
        count(*) FILTER (
            WHERE abs(price_per_kwh - generation_per_kwh - delivery_per_kwh) > 0.000001
        ) AS bad_sums
    FROM import_price_hourly
    GROUP BY ALL
),
matched AS (
    -- Every import hour must find its export credit, with the same local time.
    SELECT i.rate || ', 2026' AS slice, count(*) AS hours
    FROM import_price_hourly AS i
    JOIN export_credit_hourly AS e
      ON e.timestamp_utc = i.timestamp_utc
     AND e.timestamp_local = i.timestamp_local
     AND e.vintage = 2026
    GROUP BY i.rate
),
load_matched AS (
    -- Every hour of home use must find its price, with the same local time.
    SELECT 'sample home, 2026' AS slice, count(*) AS hours
    FROM load_hourly AS l
    JOIN import_price_hourly AS i
      ON i.timestamp_utc = l.timestamp_utc
     AND i.timestamp_local = l.timestamp_local
     AND i.rate = 'TOU-DR1'
),
solar_matched AS (
    -- Every hour of solar must find its hour of home use.
    SELECT s.system_kw::INTEGER || ' kW, 2026' AS slice,
           count(*) AS hours,
           -- The sun is never up from 9 p.m. to 5 a.m. in San Diego.
           count(*) FILTER (
               WHERE s.kwh_produced > 0
                 AND (hour(s.timestamp_local) >= 21 OR hour(s.timestamp_local) < 5)
           ) AS night_hours
    FROM solar_hourly AS s
    JOIN load_hourly AS l
      ON l.timestamp_utc = s.timestamp_utc
     AND l.timestamp_local = s.timestamp_local
    GROUP BY s.system_kw
),
bill_sums AS (
    -- Every line on a bill, added up again without the Python code.
    SELECT scenario, rate, month,
           round(sum(amount), 2) AS line_total,
           sum(quantity) FILTER (
               WHERE line IN ('on_peak', 'off_peak', 'super_off_peak')
           ) AS kwh
    FROM bill_lines
    GROUP BY scenario, rate, month
),
bills AS (
    SELECT m.rate || ', ' || m.scenario AS slice,
           m.scenario,
           count(*) AS months,
           count(*) FILTER (WHERE abs(m.total - s.line_total) > 0.001) AS bad_totals,
           round(sum(s.kwh)) AS kwh
    FROM bill_monthly AS m
    JOIN bill_sums AS s USING (scenario, rate, month)
    GROUP BY m.rate, m.scenario
),
flow_checks AS (
    -- Energy must balance every hour, and power cannot go both ways at once.
    SELECT scenario AS slice,
           count(*) AS hours,
           count(*) FILTER (WHERE abs(kwh_used - self_used - discharged - imported) > 0.000001) AS bad_use,
           count(*) FILTER (WHERE abs(kwh_produced - self_used - charged - exported) > 0.000001) AS bad_solar,
           count(*) FILTER (WHERE imported > 0 AND exported > 0) AS both_ways
    FROM flows_hourly
    GROUP BY scenario
),
battery_steps AS (
    SELECT *, lag(battery_soc, 1, 0) OVER (PARTITION BY scenario ORDER BY timestamp_utc) AS soc_before
    FROM flows_hourly
    WHERE scenario LIKE '%battery'
),
battery_checks AS (
    SELECT scenario AS slice,
           -- 13.5 kWh is the most it can hold.
           count(*) FILTER (WHERE battery_soc < 0 OR battery_soc > 13.5) AS out_of_range,
           -- What it holds changes only by charging (less the 11% loss) and discharging.
           count(*) FILTER (
               WHERE abs(battery_soc - soc_before - 0.89 * charged + discharged) > 0.000001
           ) AS bad_steps,
           count(*) FILTER (
               WHERE discharged > 0 AND hour(timestamp_local) NOT BETWEEN 16 AND 20
           ) AS wrong_hours,
           -- It charges only from solar the home did not need, at 5 kW or less.
           count(*) FILTER (
               WHERE charged > kwh_produced - self_used + 0.000001 OR charged > 5
           ) AS bad_charging
    FROM battery_steps
    GROUP BY scenario
),
sizing_bills AS (
    -- The 5 kW rows of the size table must match the full bills.
    SELECT count(*) FILTER (WHERE abs(s.bill - b.total) > 0.005) + 2 - count(*) AS bad_bills
    FROM sizing AS s
    JOIN (SELECT scenario, sum(total) AS total FROM bill_monthly GROUP BY scenario) AS b
      ON b.scenario = CASE WHEN s.battery THEN 'solar 5 kW + battery' ELSE 'solar 5 kW' END
    WHERE s.size_kw = 5
),
sizing_sql AS (
    -- Work out every no-battery size again in SQL, straight from the hourly tables.
    SELECT s.size_kw,
           1.0578 * sum(least(l.kwh_used, v.kwh_produced * s.size_kw / 5) * p.price_per_kwh
                        + greatest(v.kwh_produced * s.size_kw / 5 - l.kwh_used, 0)
                          * (e.generation_credit_per_kwh + e.delivery_credit_per_kwh)) AS saves
    FROM (SELECT size_kw FROM sizing WHERE NOT battery) AS s
    CROSS JOIN load_hourly AS l
    JOIN solar_hourly AS v ON v.timestamp_utc = l.timestamp_utc AND v.system_kw = 5
    JOIN import_price_hourly AS p ON p.timestamp_utc = l.timestamp_utc AND p.rate = 'EV-TOU-5'
    JOIN export_credit_hourly AS e ON e.timestamp_utc = l.timestamp_utc AND e.vintage = 2026
    GROUP BY s.size_kw
),
sizing_checks AS (
    -- Cents are rounded line by line in the bills, so allow 25 cents a year.
    SELECT count(*) FILTER (WHERE abs(s.saves - q.saves) > 0.25) AS bad_sizes
    FROM sizing AS s JOIN sizing_sql AS q USING (size_kw)
    WHERE NOT s.battery
),
timing_checks AS (
    SELECT (abs((SELECT sum(home_value + export_value) FROM timing_by_hour)
                - (SELECT saves FROM sizing WHERE size_kw = 5 AND NOT battery)) > 0.25)::INTEGER
               AS bad_timing
),
sql_credits AS (
    -- Work out each month's credits again in SQL, without the Python code.
    SELECT f.scenario, month(f.timestamp_local) AS month,
           round(sum(f.exported * e.generation_credit_per_kwh), 2) AS generation,
           round(sum(f.exported * e.delivery_credit_per_kwh), 2) AS delivery
    FROM flows_hourly AS f
    JOIN export_credit_hourly AS e
      ON e.timestamp_utc = f.timestamp_utc AND e.vintage = 2026
    GROUP BY ALL
),
ledger_checks AS (
    SELECT l.scenario AS slice,
           count(*) FILTER (
               WHERE abs(l.earned - CASE l.kind WHEN 'generation' THEN s.generation
                                                ELSE s.delivery END) > 0.001
           ) AS bad_earned,
           count(*) FILTER (WHERE abs(l.opening + l.earned - l.used - l.closing) > 0.001) AS bad_balance,
           count(*) FILTER (WHERE l.used > l.charges + 0.001) AS overspent
    FROM credit_ledger AS l
    JOIN sql_credits AS s USING (scenario, month)
    GROUP BY l.scenario
),
year_bills AS (
    SELECT sum(total) FILTER (WHERE scenario = 'no solar' AND rate = 'TOU-DR1') AS before,
           sum(total) FILTER (WHERE scenario = 'no solar' AND rate = 'EV-TOU-5') AS switched,
           sum(total) FILTER (WHERE scenario = 'solar 5 kW') AS after
    FROM bill_monthly
),
comparison AS (
    -- The comparison must start and end on the same bills as the rest.
    SELECT count(*) FILTER (
               WHERE s."case" LIKE 'Base%'
                 AND (abs(s.before - y.before) > 0.001
                      OR abs(s.after_rate_switch - y.switched) > 0.001
                      OR abs(s.after_solar - y.after) > 0.001)
           ) AS bad_base,
           (SELECT count(*) FROM (SELECT last(savings) AS end_value FROM gap_steps) AS g
            WHERE abs(g.end_value - any_value(y.before - y.after)) > 0.01) AS bad_end
    FROM sensitivity AS s, year_bills AS y
),
home_months AS (
    -- Rebuild every home's bills in SQL. Lines are not rounded here, so the
    -- yearly totals can differ by a few cents.
    SELECT h.home_id, month(h.timestamp_local) AS month,
           count(DISTINCT h.timestamp_local::DATE) AS days,
           sum(h.kwh_used) AS kwh,
           sum(h.kwh_used * d.price_per_kwh) AS old_energy,
           sum(greatest(h.kwh_used - s.kwh_produced, 0) * v.price_per_kwh) AS new_energy,
           sum(greatest(s.kwh_produced - h.kwh_used, 0)
               * (e.generation_credit_per_kwh + e.delivery_credit_per_kwh)) AS credits
    FROM homes_load_hourly AS h
    JOIN solar_hourly AS s ON s.timestamp_utc = h.timestamp_utc AND s.system_kw = 5
    JOIN import_price_hourly AS d ON d.timestamp_utc = h.timestamp_utc AND d.rate = 'TOU-DR1'
    JOIN import_price_hourly AS v ON v.timestamp_utc = h.timestamp_utc AND v.rate = 'EV-TOU-5'
    JOIN export_credit_hourly AS e ON e.timestamp_utc = h.timestamp_utc AND e.vintage = 2026
    GROUP BY ALL
),
baseline AS (
    -- January 1, April 1, June 1 and August 1, 2026 rate sheets.
    SELECT month,
           CASE WHEN month <= 3 THEN 0.10905 WHEN month <= 5 THEN 0.10892
                WHEN month <= 7 THEN 0.10663 ELSE 0.10702 END AS credit,
           1.3 * CASE WHEN month BETWEEN 6 AND 10 THEN 9.0 ELSE 9.2 END AS kwh_per_day
    FROM range(1, 13) AS months(month)
),
home_years AS (
    SELECT home_id,
           1.0578 * sum(old_energy - credit * least(kwh, kwh_per_day * days)
                        + 0.79343 * days) AS before,
           1.0578 * sum(new_energy - credits + 0.79343 * days) AS after
    FROM home_months JOIN baseline USING (month)
    GROUP BY home_id
),
home_checks AS (
    SELECT count(*) AS homes,
           count(*) FILTER (WHERE abs(m.before - y.before) > 0.25) AS bad_before,
           -- Leftover credits are ignored in this SQL, so allow up to $5.
           count(*) FILTER (WHERE abs(m.after - y.after) > 5) AS bad_after
    FROM many_homes AS m JOIN home_years AS y USING (home_id)
),
sample_check AS (
    SELECT count(*) AS bad_sample
    FROM many_homes AS m, sensitivity AS s, method_gap AS g
    WHERE m.home_id = 98825 AND s."case" LIKE 'Base%' AND g.method = 'Average bill'
      AND (abs(m.model_total - s.total_saves) > 0.01 OR abs(m.shortcut - g.savings) > 0.01)
),
checks AS (
    -- 2026 and 2027 are not leap years, so each has 8,760 hours.
    SELECT table_name, slice, '1. row count' AS check_name,
           8760 AS expected, row_count AS actual FROM counts
    UNION ALL
    SELECT table_name, slice, '2. no repeated hours', row_count, hours FROM counts
    UNION ALL
    SELECT table_name, slice, '3. no gaps', span, hours FROM counts
    UNION ALL
    -- In November 1 a.m. happens twice, so one clock time repeats.
    SELECT table_name, slice, '4. one repeated clock hour', 1, hours - clock_hours FROM counts
    UNION ALL
    SELECT table_name, slice, '5. no blanks', 0, blanks FROM counts
    UNION ALL
    SELECT table_name, slice, '6. no negatives', 0, negatives FROM counts
    UNION ALL
    -- On-peak is 4 to 9 p.m. every day: 5 hours x 365 days.
    SELECT 'import_price_hourly', slice, '7. on-peak hours', 1825, on_peak_hours FROM prices
    UNION ALL
    SELECT 'import_price_hourly', slice, '8. price adds up', 0, bad_sums FROM prices
    UNION ALL
    SELECT 'import_price_hourly', slice, '9. joins to export credits', 8760, hours FROM matched
    UNION ALL
    SELECT 'load_hourly', slice, '10. joins to prices', 8760, hours FROM load_matched
    UNION ALL
    SELECT 'solar_hourly', slice, '11. joins to home use', 8760, hours FROM solar_matched
    UNION ALL
    SELECT 'solar_hourly', slice, '12. no solar at night', 0, night_hours FROM solar_matched
    UNION ALL
    SELECT 'bill_monthly', slice, '13. twelve bills', 12, months FROM bills
    UNION ALL
    SELECT 'bill_monthly', slice, '14. lines add up to totals', 0, bad_totals FROM bills
    UNION ALL
    -- The bills must charge for all the power bought from the grid, no more, no less.
    SELECT 'bill_monthly', slice, '15. all use is billed',
           CASE scenario
               WHEN 'no solar' THEN (SELECT round(sum(kwh_used)) FROM load_hourly)
               ELSE (SELECT round(sum(imported)) FROM flows_hourly AS f
                     WHERE f.scenario = bills.scenario)
           END, kwh FROM bills
    UNION ALL
    SELECT 'flows_hourly', slice, '16. row count', 8760, hours FROM flow_checks
    UNION ALL
    SELECT 'flows_hourly', slice, '17. home use adds up', 0, bad_use FROM flow_checks
    UNION ALL
    SELECT 'flows_hourly', slice, '18. solar adds up', 0, bad_solar FROM flow_checks
    UNION ALL
    SELECT 'flows_hourly', slice, '19. never both ways at once', 0, both_ways FROM flow_checks
    UNION ALL
    SELECT 'credit_ledger', slice, '20. credits match SQL', 0, bad_earned FROM ledger_checks
    UNION ALL
    SELECT 'credit_ledger', slice, '21. balances add up', 0, bad_balance FROM ledger_checks
    UNION ALL
    SELECT 'credit_ledger', slice, '22. never overspent', 0, overspent FROM ledger_checks
    UNION ALL
    SELECT 'sensitivity', 'base case', '23. matches the bills', 0, bad_base FROM comparison
    UNION ALL
    SELECT 'gap_steps', 'average bill', '24. ends at the model', 0, bad_end FROM comparison
    UNION ALL
    SELECT 'many_homes', 'all homes', '25. home count', 232, homes FROM home_checks
    UNION ALL
    SELECT 'many_homes', 'all homes', '26. old bills match SQL', 0, bad_before FROM home_checks
    UNION ALL
    SELECT 'many_homes', 'all homes', '27. solar bills match SQL', 0, bad_after FROM home_checks
    UNION ALL
    SELECT 'many_homes', 'sample home', '28. matches question 6', 0, bad_sample FROM sample_check
    UNION ALL
    SELECT 'flows_hourly', slice, '29. battery stays in range', 0, out_of_range FROM battery_checks
    UNION ALL
    SELECT 'flows_hourly', slice, '30. battery energy adds up', 0, bad_steps FROM battery_checks
    UNION ALL
    SELECT 'flows_hourly', slice, '31. discharges 4 to 9 only', 0, wrong_hours FROM battery_checks
    UNION ALL
    SELECT 'flows_hourly', slice, '32. charges from solar only', 0, bad_charging FROM battery_checks
    UNION ALL
    SELECT 'sizing', '5 kW', '33. matches the bills', 0, bad_bills FROM sizing_bills
    UNION ALL
    SELECT 'sizing', 'no battery', '34. savings match SQL', 0, bad_sizes FROM sizing_checks
    UNION ALL
    -- The sample home's battery savings must match in both places.
    SELECT 'many_homes', 'sample home', '36. battery matches', 0,
           (SELECT count(*) FILTER (WHERE abs(h.battery_adds - s.battery_adds) > 0.011)
                   + 1 - count(*)
            FROM many_homes AS h, sizing AS s
            WHERE h.home_id = 98825 AND s.size_kw = 5 AND s.battery)
    UNION ALL
    SELECT 'timing_by_hour', '5 kW', '35. adds up to savings', 0, bad_timing FROM timing_checks
)
SELECT
    table_name,
    slice,
    check_name,
    expected,
    actual,
    CASE WHEN expected = actual THEN 'PASS' ELSE 'FAIL' END AS result
FROM checks
ORDER BY table_name, slice, CAST(split_part(check_name, '.', 1) AS INTEGER);
