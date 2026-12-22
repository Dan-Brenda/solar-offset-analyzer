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
    SELECT rate, month,
           round(sum(amount), 2) AS line_total,
           sum(quantity) FILTER (
               WHERE line IN ('on_peak', 'off_peak', 'super_off_peak')
           ) AS kwh
    FROM bill_lines
    WHERE scenario = 'no solar'
    GROUP BY rate, month
),
bills AS (
    SELECT m.rate || ', no solar' AS slice,
           count(*) AS months,
           count(*) FILTER (WHERE abs(m.total - s.line_total) > 0.001) AS bad_totals,
           round(sum(s.kwh)) AS kwh
    FROM bill_monthly AS m
    JOIN bill_sums AS s USING (rate, month)
    WHERE m.scenario = 'no solar'
    GROUP BY m.rate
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
    -- The bills must charge for all the power the home used, no more, no less.
    SELECT 'bill_monthly', slice, '15. all use is billed',
           (SELECT round(sum(kwh_used)) FROM load_hourly), kwh FROM bills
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
