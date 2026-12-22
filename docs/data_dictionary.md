# Data dictionary

The first five tables have one row per hour. `bill_monthly` has one row per month and scenario. These are planned tables; types and notes are added as each is built. Built so far: `export_credit_hourly`, `import_price_hourly`, `load_hourly`, `solar_hourly`, `flows_hourly`, `credit_ledger`, `bill_lines` and `bill_monthly`.

| Table | Columns | Unit |
|---|---|---|
| `load_hourly` | timestamp_utc, timestamp_local, kwh_used | kWh |
| `solar_hourly` | timestamp_utc, timestamp_local, system_kw, kwh_produced | kWh |
| `import_price_hourly` | timestamp_utc, timestamp_local, rate, season, tou_period, price_per_kwh, generation_per_kwh, delivery_per_kwh, nonbypassable_per_kwh | $/kWh |
| `export_credit_hourly` | timestamp_utc, timestamp_local, vintage, generation_credit_per_kwh, delivery_credit_per_kwh | $/kWh |
| `flows_hourly` | scenario, timestamp_utc, timestamp_local, kwh_used, kwh_produced, self_used, exported, imported, charged, discharged, battery_soc | kWh |
| `credit_ledger` | scenario, month, kind, opening, earned, charges, used, closing | $ |
| `bill_lines` | scenario, rate, month, line, quantity, unit, price, amount | $ |
| `bill_monthly` | scenario, rate, month, kwh, energy_charges, baseline_credit, fixed_charges, export_credits, franchise_fee, total | $ |

## export_credit_hourly

One row per hour, vintage and calendar year. Built by `scripts/download_exports.py`.

| Column | Type | Meaning |
|---|---|---|
| `timestamp_utc` | timestamp | Start of the hour in UTC. Never repeats or skips, so use it to join tables. |
| `timestamp_local` | timestamp | Start of the hour on a San Diego clock. One hour is skipped in March and one repeats in November. |
| `vintage` | integer | The year the solar application was filed. It sets which price file applies. |
| `generation_credit_per_kwh` | decimal | Credit for the energy itself. |
| `delivery_credit_per_kwh` | decimal | Credit for the value to the grid wires. |

Years held: vintage 2026 has 2026 and 2027. Vintage 2027 has 2027. The shared year, 2027, is for comparing the two vintages.

## import_price_hourly

One row per hour of 2026 for each rate. Built by `scripts/download_rates.py`.

| Column | Type | Meaning |
|---|---|---|
| `timestamp_utc`, `timestamp_local` | timestamp | Same as in `export_credit_hourly`. |
| `rate` | text | `TOU-DR1` or `EV-TOU-5`. |
| `season` | text | `summer` is June 1 to October 31. `winter` is the rest. |
| `tou_period` | text | `on_peak`, `off_peak` or `super_off_peak`. |
| `price_per_kwh` | decimal | Total price before the baseline credit, the daily charge and city fees. |
| `generation_per_kwh` | decimal | The part for the energy itself. |
| `delivery_per_kwh` | decimal | Everything else. Generation plus delivery equals the price. |
| `nonbypassable_per_kwh` | decimal | The part of delivery that export credits can never pay for. |

## load_hourly

One row per hour of 2026 for the sample home. Built by `scripts/download_load.py`.

| Column | Type | Meaning |
|---|---|---|
| `timestamp_utc`, `timestamp_local` | timestamp | Same as in `export_credit_hourly`. |
| `kwh_used` | decimal | All electricity the home uses in that hour, before any solar. |

## solar_hourly

One row per hour of 2026 for each system size. Built by `scripts/download_solar.py`.

| Column | Type | Meaning |
|---|---|---|
| `timestamp_utc`, `timestamp_local` | timestamp | Same as in `export_credit_hourly`. |
| `system_kw` | decimal | Panel size in kW. The file has 5. Other sizes are scaled from it. |
| `kwh_produced` | decimal | Usable solar energy made in that hour, after losses. |

## bill_lines and bill_monthly

The no-solar rows are built by `scripts/build_baseline.py` and the solar rows by `scripts/build_solar.py`. `bill_lines` has one row for each line on each bill, so any total can be traced. `bill_monthly` adds the lines up.

| Line | Quantity times price |
|---|---|
| `on_peak`, `off_peak`, `super_off_peak` | kWh used in the period, times the period's price |
| `baseline_credit` | kWh up to 130% of the baseline allowance, times the credit (a negative price) |
| `base_services_charge` | days in the month, times the daily charge |
| `generation_credit`, `delivery_credit` | export credits used that month, as money off |
| `franchise_fee` | the total of the lines above, times 5.78% |

## flows_hourly

One row per hour for each solar scenario. `scripts/build_solar.py` builds `solar 5 kW`, and `scripts/build_sizing_battery.py` builds `solar 5 kW + battery`.

- `kwh_used` = `self_used` + `discharged` + `imported`
- `kwh_produced` = `self_used` + `charged` + `exported`

| Column | Meaning |
|---|---|
| `charged` | Extra solar put into the battery. |
| `discharged` | Battery energy used by the home. |
| `battery_soc` | Energy the battery can still give at the end of the hour. It goes up by 89% of `charged` and down by `discharged`. |

The three battery columns are zero when there is no battery.

## credit_ledger

One row per month and kind of credit (`generation` or `delivery`). Built by `scripts/build_solar.py`.

| Column | Meaning |
|---|---|
| `opening` | Credits saved from earlier months. |
| `earned` | Credits from this month's exports. |
| `charges` | Charges this kind of credit is allowed to pay. Leaves out non-bypassable charges. |
| `used` | The smaller of `opening` + `earned` and `charges`. |
| `closing` | What carries forward. |

## Comparison tables

Built by `scripts/build_comparison.py`.

| Table | One row per | What it holds |
|---|---|---|
| `method_gap` | method | The shortcut's inputs and yearly savings, next to the model's |
| `gap_steps` | step | How savings change as each guess is swapped for the model's value |
| `sensitivity` | what-if case | Yearly bills, savings and credits |
| `homes_load_hourly` | home and hour | Hourly use for all matching homes, built by `scripts/download_homes.py` |
| `many_homes` | home | Yearly use, bills, shortcut savings, model savings and what a battery adds, built by `scripts/build_many_homes.py` |

## Sizing, battery and timing tables

Built by `scripts/build_sizing_battery.py`.

| Table | One row per | What it holds |
|---|---|---|
| `sizing` | system size, with and without a battery | Solar made, bill, savings, `last_kw_saves` (what the last kW added) and `battery_adds` (what the battery added) |
| `timing_by_hour` | hour of the day | Solar made and its yearly value, used at home and exported, 5 kW with no battery |

## App files in `data/sample/`

Built by `scripts/build_app_data.py`. The public app reads only these and the rate files.

| File | What it holds |
|---|---|
| `app_hours.parquet` | One row per hour of 2026: the sample home's use, 5 kW of solar, and 2026 export credits |
| `app_prices.parquet` | A copy of `import_price_hourly` |
| `app_homes.csv` | One row per modeled home: yearly use, shortcut savings, model savings, and what a battery adds |
| `app_sizes.csv` | Savings by system size, within SDG&E's size limit |

## Rate files in `data/rates/`

Copied from SDG&E's rate sheets. `sdge_energy_rates_2026.csv` has every price part per kWh. `sdge_daily_charges_2026.csv` has the Base Services Charge per day and the baseline credit per kWh. `calculator_assumptions.csv` has the public calculators' settings; a blank price means the home's own average price.
