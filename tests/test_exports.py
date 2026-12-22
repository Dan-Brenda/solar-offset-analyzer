"""Export credit tests. The prices here are made up; no download is needed."""

import pandas as pd
import pytest

from offset.exports import tidy_exports
from offset.load import check_hours, expected_hours


def fake_raw(year=2026):
    """Build a file shaped like SDG&E's, with made-up prices."""
    utc = expected_hours(year)
    local = utc.tz_convert("America/Los_Angeles")
    parts = []
    for rin, price in [("USCA-XXSD-NB26-0000", 0.08), ("USCA-SDXX-NB26-0000", 0.01)]:
        parts.append(
            pd.DataFrame(
                {
                    "RIN": rin,
                    "RateName": "NBT26",
                    "DateStart": utc.strftime("%m/%d/%Y"),
                    "TimeStart": utc.strftime("%H:%M:%S"),
                    "ValueName": [f"{t:%b} Weekday HS{t.hour}" for t in local],
                    "Value": price,
                    "Unit": "export $/kWh",
                }
            )
        )
    return pd.concat(parts, ignore_index=True)


def test_one_row_per_hour_with_both_credits():
    table = tidy_exports(fake_raw(), 2026, 2026)
    assert len(table) == 8760
    assert (table["generation_credit_per_kwh"] == 0.08).all()
    assert (table["delivery_credit_per_kwh"] == 0.01).all()


def test_clock_change_days():
    table = tidy_exports(fake_raw(), 2026, 2026)
    per_day = table.groupby(table["timestamp_local"].dt.strftime("%Y-%m-%d")).size()
    assert per_day["2026-03-08"] == 23
    assert per_day["2026-11-01"] == 25
    assert (per_day.drop(["2026-03-08", "2026-11-01"]) == 24).all()


def test_missing_hour_is_caught():
    raw = fake_raw()
    missing = (raw["DateStart"] == "06/01/2026") & (raw["TimeStart"] == "12:00:00")
    with pytest.raises(ValueError, match="1 missing"):
        tidy_exports(raw[~missing], 2026, 2026)


def test_wrong_vintage_is_caught():
    with pytest.raises(ValueError, match="NBT27"):
        tidy_exports(fake_raw(), 2027, 2026)


def test_wrong_time_zone_is_caught():
    raw = fake_raw()
    raw["ValueName"] = raw["ValueName"].str.replace(r"HS\d+", "HS0", regex=True)
    with pytest.raises(ValueError, match="labels"):
        tidy_exports(raw, 2026, 2026)


def test_repeated_hour_is_caught():
    hours = expected_hours(2026)
    with pytest.raises(ValueError, match="1 repeated"):
        check_hours(hours.append(hours[:1]), 2026, "test")


def test_leap_year_has_8784_hours():
    assert len(expected_hours(2028)) == 8784
