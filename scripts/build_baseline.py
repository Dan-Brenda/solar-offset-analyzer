"""Build the monthly bills with no solar, on both rates.

Run from the repo folder, after the four download scripts:
    .\\.venv\\Scripts\\python.exe scripts\\build_baseline.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.bill import bill_lines, monthly_totals  # noqa: E402

PROCESSED = ROOT / "data" / "processed"


def main():
    use = pd.read_parquet(PROCESSED / "load_hourly.parquet")
    use = use[["timestamp_utc", "kwh_used"]].rename(columns={"kwh_used": "kwh"})
    prices = pd.read_parquet(PROCESSED / "import_price_hourly.parquet")
    daily = pd.read_csv(ROOT / "data" / "rates" / "sdge_daily_charges_2026.csv")

    lines = bill_lines(use, prices, daily)
    lines.insert(0, "scenario", "no solar")
    lines.to_parquet(PROCESSED / "bill_lines.parquet", index=False)
    totals = monthly_totals(lines, "no solar")
    totals.to_parquet(PROCESSED / "bill_monthly.parquet", index=False)

    for rate, table in totals.groupby("rate", sort=False):
        print(f"\n{rate}, no solar")
        print(table.drop(columns=["scenario", "rate"]).round(2).to_string(index=False))
        print(f"Year: {table['kwh'].sum():,.0f} kWh, ${table['total'].sum():,.2f}")


if __name__ == "__main__":
    main()
