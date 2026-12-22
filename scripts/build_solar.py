"""Build the monthly bills with solar, and compare them with no solar.

Run from the repo folder, after scripts\\build_baseline.py:
    .\\.venv\\Scripts\\python.exe scripts\\build_solar.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.bill import bill_lines, monthly_totals  # noqa: E402
from offset.credits import credit_ledger  # noqa: E402
from offset.flows import solar_flows  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
SCENARIO = "solar 5 kW"
RATE = "EV-TOU-5"  # Schedule NBT requires this rate for homes with new solar.
VINTAGE = 2026


def read(name):
    return pd.read_parquet(PROCESSED / f"{name}.parquet")


def replace_scenario(name, new):
    """Swap this scenario's rows in a table and keep the other scenarios."""
    old = read(name)
    old = old[old["scenario"] != SCENARIO]
    both = pd.concat([old, new], ignore_index=True)
    both.to_parquet(PROCESSED / f"{name}.parquet", index=False)
    return both


def main():
    solar = read("solar_hourly")
    flows = solar_flows(read("load_hourly"), solar[solar["system_kw"] == 5], SCENARIO)
    flows.to_parquet(PROCESSED / "flows_hourly.parquet", index=False)

    prices = read("import_price_hourly")
    prices = prices[prices["rate"] == RATE]
    credits = read("export_credit_hourly")
    credits = credits[credits["vintage"] == VINTAGE]
    credits = credits[credits["timestamp_utc"].isin(flows["timestamp_utc"])]
    ledger = credit_ledger(flows, prices, credits)
    ledger.insert(0, "scenario", SCENARIO)
    ledger.to_parquet(PROCESSED / "credit_ledger.parquet", index=False)

    use = flows[["timestamp_utc", "imported"]].rename(columns={"imported": "kwh"})
    daily = pd.read_csv(ROOT / "data" / "rates" / "sdge_daily_charges_2026.csv")
    lines = bill_lines(use, prices, daily, ledger)
    lines.insert(0, "scenario", SCENARIO)
    replace_scenario("bill_lines", lines)
    new = monthly_totals(lines, SCENARIO)
    totals = replace_scenario("bill_monthly", new)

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
