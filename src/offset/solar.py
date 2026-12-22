"""Turn a PVWatts answer into one row per hour of solar production.

What PVWatts sends back:
- 8,760 values called "ac", one per hour, in watts of usable power.
- The first value is midnight to 1 a.m. on January 1, in standard time.
  PVWatts never uses daylight saving time.
- The weather is a "typical year" built from many years, so it has no real date.
"""

import pandas as pd

from offset.load import LOCAL_ZONE, check_hours, expected_hours


def tidy_solar(answer, system_kw, year):
    """Return one row per hour of `year` with the solar energy made."""
    watts = pd.Series(answer["outputs"]["ac"], dtype="float64")
    if len(watts) != 8760:
        raise ValueError(f"expected 8,760 hours from PVWatts, got {len(watts)}")
    if watts.isna().any() or (watts < 0).any():
        raise ValueError("found a blank or negative hour")
    if answer["station_info"]["tz"] != -8:
        raise ValueError("the weather station is not on Pacific Standard Time")

    # A San Diego year starts and ends in standard time. So the 8,760 PVWatts
    # hours line up one to one with the year's hours, counted in UTC.
    utc = expected_hours(year)
    if len(utc) != 8760:
        raise ValueError("PVWatts has no February 29, so leap years do not fit")
    check_hours(utc, year, "solar")

    return pd.DataFrame(
        {
            "timestamp_utc": utc.tz_localize(None),
            "timestamp_local": utc.tz_convert(LOCAL_ZONE).tz_localize(None),
            "system_kw": float(system_kw),
            # Watts for one hour, divided by 1,000, is kilowatt-hours.
            "kwh_produced": watts / 1000,
        }
    )
