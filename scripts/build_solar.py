"""Build the monthly bills with solar, and compare them with no solar.

Run from the repo folder, after scripts\\build_baseline.py:
    .\\.venv\\Scripts\\python.exe scripts\\build_solar.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.scenario import save_case, solar_case  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
SCENARIO = "solar 5 kW"
RATE = "EV-TOU-5"  # Schedule NBT requires this rate for homes with new solar.
VINTAGE = 2026


def read(name):
    return pd.read_parquet(PROCESSED / f"{name}.parquet")


def main():
    use = read("load_hourly")
    solar = read("solar_hourly")
    solar = solar[solar["system_kw"] == 5]
    prices = read("import_price_hourly")
    prices = prices[prices["rate"] == RATE]
    credits = read("export_credit_hourly")
    credits = credits[credits["vintage"] == VINTAGE]
    credits = credits[credits["timestamp_utc"].isin(use["timestamp_utc"])]
    daily = pd.read_csv(ROOT / "data" / "rates" / "sdge_daily_charges_2026.csv")

    case = solar_case(use, solar, prices, credits, daily, SCENARIO)
    save_case(PROCESSED, SCENARIO, case)
    flows, _, _, new = case
    totals = read("bill_monthly")

    print(f"{RATE}, {SCENARIO}")
    print(new.drop(columns=["scenario", "rate"]).round(2).to_string(index=False))

    made, kept = flows["kwh_produced"].sum(), flows["self_used"].sum()
    print(f"\nSolar made:      {made:8,.0f} kWh")
    print(f"Used at home:    {kept:8,.0f} kWh ({kept / made:.0%} of the solar)")
    print(f"Exported:        {flows['exported'].sum():8,.0f} kWh")
    print(f"Still imported:  {flows['imported'].sum():8,.0f} kWh")

    year = totals.groupby(["scenario", "rate"])["total"].sum()
    before = year["no solar", "TOU-DR1"]
    switched = year["no solar", RATE]
    after = year[SCENARIO, RATE]
    print(f"\nTOU-DR1, no solar:    ${before:9,.2f}")
    print(f"EV-TOU-5, no solar:   ${switched:9,.2f}  (rate switch saves ${before - switched:,.2f})")
    print(f"EV-TOU-5, with solar: ${after:9,.2f}  (solar saves ${switched - after:,.2f})")


if __name__ == "__main__":
    main()
