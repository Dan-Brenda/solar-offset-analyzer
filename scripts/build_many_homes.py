"""Run the shortcut and the model on every matching home, and draw the chart.

Takes about a minute. Run from the repo folder, after download_homes.py:
    .\\.venv\\Scripts\\python.exe scripts\\build_many_homes.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.bill import bill_lines, monthly_totals  # noqa: E402
from offset.chart import many_homes_svg  # noqa: E402
from offset.scenario import solar_case  # noqa: E402
from offset.shortcut import shortcut_savings  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
RATES = ROOT / "data" / "rates"


def read(name):
    return pd.read_parquet(PROCESSED / f"{name}.parquet")


def main():
    homes = read("homes_load_hourly")
    solar = read("solar_hourly")
    solar = solar[solar["system_kw"] == 5]
    prices = read("import_price_hourly")
    ev_prices = prices[prices["rate"] == "EV-TOU-5"]
    credits = read("export_credit_hourly")
    credits = credits[
        (credits["vintage"] == 2026) & (credits["timestamp_local"].dt.year == 2026)
    ]
    daily = pd.read_csv(RATES / "sdge_daily_charges_2026.csv")
    guess = pd.read_csv(RATES / "calculator_assumptions.csv").iloc[0]
    made = solar["kwh_produced"].sum()

    rows = []
    for home_id, use in homes.groupby("home_id"):
        use = use.drop(columns="home_id")
        kwh = use[["timestamp_utc", "kwh_used"]].rename(columns={"kwh_used": "kwh"})
        bills = monthly_totals(bill_lines(kwh, prices, daily), "no solar")
        year = bills.groupby("rate")["total"].sum()
        flows, _, _, with_solar = solar_case(use, solar, ev_prices, credits, daily, "solar")
        with_battery = solar_case(
            use, solar, ev_prices, credits, daily, "battery", battery=True
        )[3]
        before, switched = year["TOU-DR1"], year["EV-TOU-5"]
        after = with_solar["total"].sum()
        used = use["kwh_used"].sum()
        rows.append(
            {
                "home_id": home_id,
                "kwh_used": used,
                "share_used_at_home": flows["self_used"].sum() / made,
                "before": round(before, 2),
                "after": round(after, 2),
                "shortcut": round(
                    shortcut_savings(
                        made, guess["self_use_share"], before / used, guess["export_price_per_kwh"]
                    ),
                    2,
                ),
                "model_total": round(before - after, 2),
                "model_solar_only": round(switched - after, 2),
                "battery_adds": round(after - with_battery["total"].sum(), 2),
            }
        )
        if len(rows) % 50 == 0:
            print(f"  {len(rows)} homes done")

    table = pd.DataFrame(rows)
    table.to_parquet(PROCESSED / "many_homes.parquet", index=False)
    chart = ROOT / "docs" / "many_homes.svg"
    chart.write_text(many_homes_svg(table), encoding="utf-8")

    off = table["shortcut"] / table["model_total"] - 1
    print(f"\n{len(table)} homes, same 5 kW system, yearly savings")
    for name in ["shortcut", "model_total", "model_solar_only"]:
        low, mid, high = table[name].min(), table[name].median(), table[name].max()
        print(f"{name:17} lowest ${low:8,.2f}   middle ${mid:8,.2f}   highest ${high:8,.2f}")
    print(f"Shortcut within 10% of the model's total: {(off.abs() <= 0.10).mean():.0%} of homes")
    print(f"Saved {chart.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
