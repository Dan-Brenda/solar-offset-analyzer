"""Try system sizes from 1 to 10 kW, with and without a battery.

Run from the repo folder, after scripts\\build_solar.py:
    .\\.venv\\Scripts\\python.exe scripts\\build_sizing_battery.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.chart import battery_svg, sizing_svg, timing_svg  # noqa: E402
from offset.bill import FRANCHISE_FEE  # noqa: E402
from offset.scenario import save_case, solar_case  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
RATE = "EV-TOU-5"
SIZES = range(1, 11)
SIZE_LIMIT = 1.50  # Schedule NBT, Special Condition 4b: 150% of yearly use.


def read(name):
    return pd.read_parquet(PROCESSED / f"{name}.parquet")


def value_by_hour(flows, prices, credits):
    """Yearly value of the solar made in each hour of the day, with the city fee."""
    keys = ["timestamp_utc", "timestamp_local"]
    table = flows.merge(prices, on=keys, validate="one_to_one").merge(
        credits, on=keys, validate="one_to_one"
    )
    fee = 1 + FRANCHISE_FEE
    credit = table["generation_credit_per_kwh"] + table["delivery_credit_per_kwh"]
    table["home_value"] = table["self_used"] * table["price_per_kwh"] * fee
    table["export_value"] = table["exported"] * credit * fee
    table["hour"] = table["timestamp_local"].dt.hour
    table = table.rename(columns={"kwh_produced": "made"})
    columns = ["made", "self_used", "exported", "home_value", "export_value"]
    return table.groupby("hour")[columns].sum().reset_index()


def main():
    use = read("load_hourly")
    solar = read("solar_hourly")
    five_kw = solar[solar["system_kw"] == 5].reset_index(drop=True)
    prices = read("import_price_hourly")
    prices = prices[prices["rate"] == RATE]
    credits = read("export_credit_hourly")
    credits = credits[
        (credits["vintage"] == 2026) & (credits["timestamp_local"].dt.year == 2026)
    ]
    daily = pd.read_csv(ROOT / "data" / "rates" / "sdge_daily_charges_2026.csv")
    bills = read("bill_monthly")
    no_solar = bills[(bills["scenario"] == "no solar") & (bills["rate"] == RATE)]
    before = no_solar["total"].sum()
    used = use["kwh_used"].sum()

    rows = []
    for size in SIZES:
        # PVWatts output grows in step with system size.
        scaled = five_kw.assign(
            system_kw=float(size), kwh_produced=five_kw["kwh_produced"] * size / 5
        )
        for battery in [False, True]:
            name = f"solar {size} kW" + (" + battery" if battery else "")
            case = solar_case(use, scaled, prices, credits, daily, name, battery)
            flows, ledger, _, monthly = case
            if size == 5 and battery:
                save_case(PROCESSED, name, case)
                with_battery = monthly
            if size == 5 and not battery:
                solar_only = monthly
                timing = value_by_hour(flows, prices, credits)
            made = flows["kwh_produced"].sum()
            rows.append(
                {
                    "size_kw": size,
                    "battery": battery,
                    "made": made,
                    "made_share_of_use": made / used,
                    "allowed": made <= SIZE_LIMIT * used,
                    "used_at_home": flows["self_used"].sum() + flows["discharged"].sum(),
                    "exported": flows["exported"].sum(),
                    "imported": flows["imported"].sum(),
                    "credits_used": ledger["used"].sum(),
                    "credits_left_over": ledger.groupby("kind")["closing"].last().sum(),
                    "bill": round(monthly["total"].sum(), 2),
                    "saves": round(before - monthly["total"].sum(), 2),
                }
            )

    table = pd.DataFrame(rows)
    # What the last kW added, and what the battery added.
    table["last_kw_saves"] = (
        table.groupby("battery")["saves"].diff().fillna(table["saves"]).round(2)
    )
    without = table[~table["battery"]].set_index("size_kw")["saves"]
    table["battery_adds"] = (
        table["saves"] - table["size_kw"].map(without)
    ).where(table["battery"]).round(2)
    table.to_parquet(PROCESSED / "sizing.parquet", index=False)
    timing.to_parquet(PROCESSED / "timing_by_hour.parquet", index=False)

    months = solar_only[["month", "total"]].rename(columns={"total": "solar_only"})
    months = months.merge(
        with_battery[["month", "total"]].rename(columns={"total": "with_battery"}), on="month"
    )
    limit_kw = SIZE_LIMIT * used / (five_kw["kwh_produced"].sum() / 5)
    docs = ROOT / "docs"
    (docs / "sizing.svg").write_text(sizing_svg(table, limit_kw), encoding="utf-8")
    (docs / "battery.svg").write_text(battery_svg(months), encoding="utf-8")
    (docs / "timing.svg").write_text(timing_svg(timing), encoding="utf-8")

    show = ["size_kw", "battery", "allowed", "made", "exported", "bill", "saves",
            "last_kw_saves", "battery_adds"]
    print(table[show].round(2).to_string(index=False))
    print(f"\nSDG&E size limit for this home: about {limit_kw:.1f} kW")
    row = table[(table["size_kw"] == 5) & table["battery"]].iloc[0]
    print(f"At 5 kW, the battery saves ${row['battery_adds']:,.2f} more a year.")
    print("Saved three charts in docs: sizing.svg, battery.svg and timing.svg")


if __name__ == "__main__":
    main()
