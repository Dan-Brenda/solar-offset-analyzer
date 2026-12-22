"""Home load tests, with a made-up home. No download is needed."""

import pandas as pd
import pytest

from offset.load import TOTAL_KWH, first_match, tidy_load


def fake_home():
    """A 2018 home shaped like ResStock's file: 15-minute rows, zero use."""
    times = pd.date_range("2018-01-01 00:15", periods=35040, freq="15min")
    return pd.DataFrame({"timestamp": times, TOTAL_KWH: 0.0})


def hour_of_use(eastern_end_time):
    """Put 1 kWh in one 15-minute row and see which model hour it lands in."""
    raw = fake_home()
    raw.loc[raw["timestamp"] == eastern_end_time, TOTAL_KWH] = 1.0
    table = tidy_load(raw, 2026)
    used = table[table["kwh_used"] > 0]
    assert used["kwh_used"].tolist() == [1.0]
    return str(used["timestamp_local"].iloc[0])


def test_weekdays_line_up():
    assert first_match(2026) == pd.Timestamp("2018-01-04")


@pytest.mark.parametrize(
    "eastern_end_time, san_diego_hour",
    [
        # Winter: 3 hours behind Eastern Standard Time, 3 days earlier.
        ("2018-01-10 20:15", "2026-01-07 17:00:00"),
        # The row marked 8:00 p.m. covers 7:45 to 8:00, so it is the 4 p.m. hour.
        ("2018-01-10 20:00", "2026-01-07 16:00:00"),
        # Summer: San Diego is on daylight time, only 2 hours behind.
        ("2018-07-18 20:15", "2026-07-15 18:00:00"),
        # The first days of 2018 move to the end of the model year.
        ("2018-01-02 12:15", "2026-12-30 09:00:00"),
    ],
)
def test_time_moves_to_the_right_hour(eastern_end_time, san_diego_hour):
    assert hour_of_use(eastern_end_time) == san_diego_hour


def test_missing_row_is_caught():
    with pytest.raises(ValueError, match="35,040"):
        tidy_load(fake_home().iloc[1:], 2026)


def test_negative_use_is_caught():
    raw = fake_home()
    raw.loc[10, TOTAL_KWH] = -1.0
    with pytest.raises(ValueError, match="negative"):
        tidy_load(raw, 2026)
