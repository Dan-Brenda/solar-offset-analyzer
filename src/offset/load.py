"""Checks that every hourly table must pass before it is used."""

import pandas as pd

LOCAL_ZONE = "America/Los_Angeles"


def expected_hours(year):
    """Every hour of one San Diego calendar year, as UTC times.

    UTC never changes its clocks, so it has no missing or repeated hours.
    A normal year has 8,760 hours and a leap year has 8,784.
    """
    start = pd.Timestamp(f"{year}-01-01", tz=LOCAL_ZONE).tz_convert("UTC")
    end = pd.Timestamp(f"{year + 1}-01-01", tz=LOCAL_ZONE).tz_convert("UTC")
    return pd.date_range(start, end, freq="h", inclusive="left")


def check_hours(times_utc, year, name):
    """Stop with an error if any hour of the year is repeated, missing or extra."""
    times = pd.DatetimeIndex(times_utc)
    expected = expected_hours(year)
    repeated = int(times.duplicated().sum())
    missing = len(expected.difference(times))
    extra = len(times.difference(expected))
    if repeated or missing or extra:
        raise ValueError(
            f"{name} {year}: {repeated} repeated, {missing} missing, {extra} extra hours"
        )
