"""Solar flow, credit and bill tests with made-up numbers."""

import pandas as pd
import pytest

from offset.bill import bill_lines, monthly_totals
from offset.credits import credit_ledger
from offset.flows import solar_flows

# One hour at noon on the first day of three months keeps the math easy.
TIMES = pd.DataFrame(
    {
        "timestamp_utc": pd.to_datetime(["2026-01-01 20:00", "2026-02-01 20:00", "2026-03-01 20:00"]),
        "timestamp_local": pd.to_datetime(["2026-01-01 12:00", "2026-02-01 12:00", "2026-03-01 12:00"]),
    }
)
PRICES = TIMES.assign(
    rate="TEST",
    season="winter",
    tou_period="off_peak",
    price_per_kwh=0.50,
    generation_per_kwh=0.20,
    delivery_per_kwh=0.30,
    nonbypassable_per_kwh=0.05,
)
CREDITS = TIMES.assign(
    vintage=2026, generation_credit_per_kwh=0.10, delivery_credit_per_kwh=0.01
)


def flows(imported, exported):
    return TIMES.assign(imported=imported, exported=exported)


def test_every_hour_balances():
    use = TIMES.assign(kwh_used=[3.0, 1.0, 2.0])
    solar = TIMES.assign(kwh_produced=[1.0, 4.0, 2.0])
    table = solar_flows(use, solar, "test")
    assert table["self_used"].tolist() == [1.0, 1.0, 2.0]
    assert table["exported"].tolist() == [0.0, 3.0, 0.0]
    assert table["imported"].tolist() == [2.0, 0.0, 0.0]


def test_different_hours_are_caught():
    use = TIMES.assign(kwh_used=1.0)
    with pytest.raises(ValueError, match="same hours"):
        solar_flows(use, use.iloc[1:].rename(columns={"kwh_used": "kwh_produced"}), "test")


def test_unused_credits_roll_over():
    # January exports 100 kWh and imports 10. February imports 100.
    ledger = credit_ledger(flows([10.0, 100.0, 0.0], [100.0, 0.0, 0.0]), PRICES, CREDITS)
    generation = ledger[ledger["kind"] == "generation"]
    assert generation["earned"].tolist() == [10.0, 0.0, 0.0]
    assert generation["charges"].tolist() == [2.0, 20.0, 0.0]
    assert generation["used"].tolist() == [2.0, 8.0, 0.0]
    assert generation["closing"].tolist() == [8.0, 0.0, 0.0]


def test_credits_never_pay_nonbypassable_charges():
    # Huge exports. Delivery is $0.30, but $0.05 of it is non-bypassable.
    ledger = credit_ledger(flows([10.0, 0.0, 0.0], [9999.0, 0.0, 0.0]), PRICES, CREDITS)
    january = ledger[ledger["month"] == 1].set_index("kind")["used"]
    assert january["generation"] == 2.00  # 10 kWh x $0.20
    assert january["delivery"] == 2.50  # 10 kWh x ($0.30 - $0.05)


def test_one_kind_of_credit_cannot_help_the_other():
    # Generation credits are left over, and delivery charges are not covered.
    ledger = credit_ledger(flows([10.0, 0.0, 0.0], [50.0, 0.0, 0.0]), PRICES, CREDITS)
    january = ledger[ledger["month"] == 1].set_index("kind")
    assert january.loc["generation", "closing"] == 3.00
    assert january.loc["delivery", "used"] == 0.50


def test_smallest_possible_bill():
    # With more credits than it can use, the home still pays the
    # non-bypassable charges, the daily charge and the city fee.
    daily = pd.DataFrame(
        {
            "rate": ["TEST"],
            "start_date": ["2026-01-01"],
            "end_date": ["2026-12-31"],
            "base_services_charge_per_day": [1.00],
            "baseline_credit_per_kwh": [0.0],
        }
    )
    hours = flows([10.0, 0.0, 0.0], [9999.0, 0.0, 0.0])
    ledger = credit_ledger(hours, PRICES, CREDITS)
    use = hours[["timestamp_utc", "imported"]].rename(columns={"imported": "kwh"})
    bill = monthly_totals(bill_lines(use, PRICES, daily, ledger), "test").iloc[0]
    # $0.50 non-bypassable + $31.00 daily, plus 5.78%
    assert bill["total"] == 33.32
