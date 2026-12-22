# Data dictionary

The first five tables have one row per hour. `bill_monthly` has one row per month and scenario. These are planned tables; types and notes are added as each is built.

| Table | Columns | Unit |
|---|---|---|
| `load_hourly` | timestamp_local, kwh_used | kWh |
| `solar_hourly` | timestamp_local, kwh_produced (per system size) | kWh |
| `import_price_hourly` | timestamp_local, tou_period, price_per_kwh | $/kWh |
| `export_credit_hourly` | timestamp_local, vintage, credit_per_kwh | $/kWh |
| `flows_hourly` | timestamp_local, scenario, self_used, exported, imported, battery_soc | kWh |
| `bill_monthly` | month, scenario, energy_charges, export_credits, fixed_charges, total | $ |
