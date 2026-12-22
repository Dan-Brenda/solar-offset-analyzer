"""Bill tests with a made-up home and made-up prices that are easy to check."""

import pandas as pd
import pytest

from offset.bill import bill_lines, cents, monthly_totals
from offset.load import LOCAL_ZONE, expected_hours

PRICE = {"on_peak": 0.50, "off_peak": 0.30, "super_off_peak": 0.10}


def fake_prices(rate="TEST"):
    """On-peak 4 to 9 p.m., super off-peak before 6 a.m., off-peak the rest."""
    utc = expected_hours(2026)
    local = utc.tz_convert(LOCAL_ZONE)

    def period(hour):
        if 16 <= hour < 21:
            return "on_peak"
        return "super_off_peak" if hour < 6 else "off_peak"

    table = pd.DataFrame(
        {
            "timestamp_utc": utc.tz_localize(None),
            "timestamp_local": local.tz_localize(None),
            "rate": rate,
            "season": ["summer" if 6 <= t.month <= 10 else "winter" for t in local],
            "tou_period": [period(t.hour) for t in local],
        }
    )
    table["price_per_kwh"] = table["tou_period"].map(PRICE)
    return table


def fake_daily(credit, rate="TEST"):
    return pd.DataFrame(
        {
            "rate": [rate],
            "start_date": ["2026-01-01"],
            "end_date": ["2026-12-31"],
            "base_services_charge_per_day": [1.00],
            "baseline_credit_per_kwh": [credit],
        }
    )


def january(kwh_per_hour, credit):
    prices = fake_prices()
    use = prices[["timestamp_utc"]].assign(kwh=kwh_per_hour)
    lines = bill_lines(use, prices, fake_daily(credit))
    totals = monthly_totals(lines, "test")
    return totals[totals["month"] == 1].iloc[0]


def test_january_by_hand():
    # 1 kWh every hour for 31 days.
    bill = january(1.0, -0.10)
    # 155 h x $0.50 + 403 h x $0.30 + 186 h x $0.10
    assert bill["energy_charges"] == 77.50 + 120.90 + 18.60
    # 9.2 kWh x 31 days x 130% = 370.76 kWh, times $0.10
    assert bill["baseline_credit"] == -37.08
    assert bill["fixed_charges"] == 31.00
    # 5.78% of 217.00 - 37.08 + 31.00
    assert bill["franchise_fee"] == 12.19
    assert bill["total"] == 223.11


def test_credit_stops_at_the_home_s_use():
    # 0.1 kWh an hour is 74.4 kWh, well under the 370.76 limit.
    assert january(0.1, -0.10)["baseline_credit"] == -7.44


def test_no_credit_when_the_rate_has_none():
    assert january(1.0, 0.0)["baseline_credit"] == 0


def test_missing_hour_is_caught():
    prices = fake_prices()
    use = prices[["timestamp_utc"]].assign(kwh=1.0).iloc[1:]
    with pytest.raises(ValueError, match="no price"):
        bill_lines(use, prices, fake_daily(0.0))


def test_half_a_cent_rounds_like_excel():
    assert cents(0.125) == 0.13
    assert cents(-0.125) == -0.13
    assert cents(1.005) == 1.01
