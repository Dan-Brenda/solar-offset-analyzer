"""Solar tests with a made-up PVWatts answer. No key or download is needed."""

import pytest

from offset.solar import tidy_solar


def fake_answer(hour_of_year=None, hours=8760, tz=-8.0):
    """8,760 dark hours, with 1,500 watts in one of them if asked."""
    watts = [0.0] * hours
    if hour_of_year is not None:
        watts[hour_of_year] = 1500.0
    return {"outputs": {"ac": watts}, "station_info": {"tz": tz}}


@pytest.mark.parametrize(
    "day_of_year, standard_hour, clock_time",
    [
        (1, 0, "2026-01-01 00:00:00"),  # the very first value
        (15, 12, "2026-01-15 12:00:00"),  # winter: the clock is on standard time
        (196, 12, "2026-07-15 13:00:00"),  # summer: the clock is one hour ahead
        (365, 23, "2026-12-31 23:00:00"),  # the very last value
    ],
)
def test_hour_lands_on_the_right_clock_time(day_of_year, standard_hour, clock_time):
    table = tidy_solar(fake_answer((day_of_year - 1) * 24 + standard_hour), 5, 2026)
    sunny = table[table["kwh_produced"] > 0]
    assert str(sunny["timestamp_local"].iloc[0]) == clock_time
    assert sunny["kwh_produced"].tolist() == [1.5]  # 1,500 watts for an hour


def test_missing_hour_is_caught():
    with pytest.raises(ValueError, match="8,760"):
        tidy_solar(fake_answer(hours=8759), 5, 2026)


def test_wrong_time_zone_is_caught():
    with pytest.raises(ValueError, match="Pacific"):
        tidy_solar(fake_answer(tz=-7.0), 5, 2026)


def test_leap_year_is_refused():
    with pytest.raises(ValueError, match="February 29"):
        tidy_solar(fake_answer(), 5, 2028)
