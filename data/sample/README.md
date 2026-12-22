Small public sample files go here. Nothing from a real customer's meter.

`home_july_hourly.csv` is July of the modeled sample home (ResStock home 98825), moved to 2026. The hand calculation test uses it.

The `app_` files are what the public app reads: the sample home's hours, SDG&E's prices, and yearly results for 232 modeled homes. `scripts/build_app_data.py` builds them. Home data comes from ResStock 2025 Release 1 (CC BY 4.0), moved to 2026 and added up by hour.
