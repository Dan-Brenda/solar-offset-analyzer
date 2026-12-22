"""Read the home's electricity use, and check every hourly table."""

import pandas as pd

LOCAL_ZONE = "America/Los_Angeles"
TOTAL_KWH = "out.electricity.total.energy_consumption..kwh"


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


def tidy_load(raw, year):
    """Turn one ResStock home into one row per hour of the model year.

    ResStock's times need three fixes:
    1. They mark the END of each 15 minutes, so we step back 15 minutes.
    2. They are in Eastern Standard Time all year, even for California homes.
    3. They are for 2018, and we need the model year.
    """
    if len(raw) != 35040 or raw["timestamp"].duplicated().any():
        raise ValueError("expected 35,040 different 15-minute rows")
    if raw[TOTAL_KWH].isna().any() or (raw[TOTAL_KWH] < 0).any():
        raise ValueError("found a blank or negative reading")

    # 1 and 2. Start of each 15 minutes, in UTC. "Etc/GMT+5" means 5 hours
    # BEHIND UTC, which is Eastern Standard Time.
    start = raw["timestamp"] - pd.Timedelta(minutes=15)
    utc = start.dt.tz_localize("Etc/GMT+5").dt.tz_convert("UTC")

    # Add up the four 15-minute readings in each hour.
    kwh = raw[TOTAL_KWH].astype("float64")
    hourly = kwh.groupby(utc.dt.floor("h")).sum()

    # 3. Move by whole days so weekdays stay weekdays. January 4, 2018 and
    # January 1, 2026 are both Thursdays. The first days of 2018 would land
    # before the model year starts, so they go to the end of it.
    moved = hourly.index + (pd.Timestamp(f"{year}-01-01") - first_match(year))
    before = moved < expected_hours(year)[0]
    moved = moved.where(~before, moved + pd.Timedelta(days=365))
    check_hours(moved, year, "home load")

    table = pd.DataFrame({"kwh_used": hourly.to_numpy()}, index=moved).sort_index()
    local = table.index.tz_convert(LOCAL_ZONE)
    table.insert(0, "timestamp_utc", table.index.tz_localize(None))
    table.insert(1, "timestamp_local", local.tz_localize(None))
    return table.reset_index(drop=True)


def first_match(year):
    """The first day of 2018 with the same weekday as January 1 of `year`."""
    target = pd.Timestamp(f"{year}-01-01").weekday()
    days = pd.date_range("2018-01-01", periods=7)
    return next(day for day in days if day.weekday() == target)
