"""Shortcut and what-if tests with made-up numbers."""

import pandas as pd
import pytest

from offset.exports import credits_on_calendar, label_hours
from offset.load import LOCAL_ZONE, expected_hours
from offset.shortcut import explain_gap, shortcut_savings


def test_shortcut_by_hand():
    # 1,000 kWh made: 400 at $0.50 and 600 at $0.10.
    assert shortcut_savings(1000, 0.40, 0.50, 0.10) == pytest.approx(260.0)


def test_gap_steps_start_and_end_in_the_right_place():
    guess = {"self_use_share": 0.40, "price": 0.50, "export_price": 0.10}
    actual = {"self_use_share": 0.50, "price": 0.40, "export_price": 0.05}
    steps = explain_gap(1000, guess, actual)
    assert steps[0][1] == pytest.approx(260.0)
    assert steps[-1][1] == pytest.approx(225.0)  # 500 x $0.40 + 500 x $0.05
    assert sum(change for _, _, change in steps) == pytest.approx(-35.0)


def calendar(year):
    utc = expected_hours(year)
    return pd.DataFrame(
        {
            "timestamp_utc": utc.tz_localize(None),
            "timestamp_local": utc.tz_convert(LOCAL_ZONE).tz_localize(None),
        }
    )


def test_credits_move_to_the_same_kind_of_day():
    source = calendar(2027)
    labels = label_hours(source["timestamp_local"])
    # A made-up price that is different for every month, day type and hour.
    price = labels["month"] * 1000 + labels["day_off"] * 100 + labels["hour"]
    source["generation_credit_per_kwh"] = price
    source["delivery_credit_per_kwh"] = 0.0
    moved = credits_on_calendar(source, calendar(2026))
    assert len(moved) == 8760
    by_time = moved.set_index("timestamp_local")["generation_credit_per_kwh"]
    assert by_time["2026-07-01 12:00"] == 7012  # Wednesday
    assert by_time["2026-07-05 12:00"] == 7112  # Sunday
    assert by_time["2026-11-26 09:00"] == 11109  # Thanksgiving


def test_two_prices_for_one_label_are_caught():
    source = calendar(2026)
    source["generation_credit_per_kwh"] = range(len(source))
    source["delivery_credit_per_kwh"] = 0.0
    with pytest.raises(ValueError, match="more than one price"):
        credits_on_calendar(source, calendar(2026))
