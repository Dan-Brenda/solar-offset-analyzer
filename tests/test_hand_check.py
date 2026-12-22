"""The code must match Daniel's hand calculation of one bill, line by line.

The hand calculation is docs/hand_check_july.xlsx: July, no solar, TOU-DR1.
It was done in Excel from the hourly use and SDG&E's June 1, 2026 rate sheet.
This shows the code follows our reading of the tariff. It does not show a
match to a real bill.
"""

from pathlib import Path

import pandas as pd

from offset.bill import bill_lines, monthly_totals
from offset.load import LOCAL_ZONE
from offset.rates import hourly_prices, read_energy_rates

DATA = Path(__file__).resolve().parents[1] / "data"

# Column J of the workbook.
HAND_CALCULATION = {
    "on_peak": 358.23,
    "off_peak": 218.60,
    "super_off_peak": 178.81,
    "baseline_credit": -38.67,
    "base_services_charge": 24.60,
    "franchise_fee": 42.86,
}
HAND_TOTAL = 784.43


def test_july_matches_the_hand_calculation():
    july = pd.read_csv(DATA / "sample" / "home_july_hourly.csv")
    local = pd.to_datetime(july["timestamp_local"]).dt.tz_localize(LOCAL_ZONE)
    use = pd.DataFrame(
        {
            "timestamp_utc": local.dt.tz_convert("UTC").dt.tz_localize(None),
            "kwh": july["kwh_used"],
        }
    )
    rates = read_energy_rates(DATA / "rates" / "sdge_energy_rates_2026.csv")
    prices = hourly_prices(rates, "TOU-DR1", 2026)
    prices = prices[prices["timestamp_local"].dt.month == 7]
    daily = pd.read_csv(DATA / "rates" / "sdge_daily_charges_2026.csv")

    lines = bill_lines(use, prices, daily)
    assert dict(zip(lines["line"], lines["amount"])) == HAND_CALCULATION
    assert monthly_totals(lines, "no solar")["total"].tolist() == [HAND_TOTAL]
