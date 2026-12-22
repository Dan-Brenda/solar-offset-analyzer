"""Turn SDG&E's export pricing files into one tidy hourly table.

What the raw file looks like (from SDG&E's readme inside each ZIP):
- One row per hour for generation and one for delivery, for 20 years.
- DateStart and TimeStart are in UTC.
- ValueName and DayStart are in San Diego time. DayStart 1 to 7 is Monday to
  Sunday, and 8 is a holiday.
"""

import zipfile

import pandas as pd

from offset.load import LOCAL_ZONE, check_hours
from offset.rates import holidays

# The start of the RIN column says which part of the credit a row holds.
PARTS = {
    "USCA-XXSD": "generation_credit_per_kwh",
    "USCA-SDXX": "delivery_credit_per_kwh",
}


def read_export_zip(path):
    """Read the one CSV inside an SDG&E export pricing ZIP."""
    with zipfile.ZipFile(path) as archive:
        names = [n for n in archive.namelist() if n.lower().endswith(".csv")]
        if len(names) != 1:
            raise ValueError(f"{path}: expected 1 CSV, found {len(names)}")
        with archive.open(names[0]) as file:
            return pd.read_csv(file)


def tidy_exports(raw, vintage, year):
    """Return one row per hour of `year` for one vintage."""
    # 1. Make sure this is the file we think it is.
    expected_name = f"NBT{vintage % 100}"
    if set(raw["RateName"]) != {expected_name}:
        raise ValueError(f"expected only {expected_name} rows")
    if set(raw["Unit"]) != {"export $/kWh"}:
        raise ValueError("the unit is not export $/kWh")

    # 2. Read the UTC time, then work out the San Diego time.
    table = raw.copy()
    table["timestamp_utc"] = pd.to_datetime(
        table["DateStart"] + " " + table["TimeStart"],
        format="%m/%d/%Y %H:%M:%S",
        utc=True,
    )
    table["local"] = table["timestamp_utc"].dt.tz_convert(LOCAL_ZONE)

    # 3. Keep one San Diego calendar year.
    table = table[table["local"].dt.year == year]

    # 4. SDG&E also labels each row with its local month and hour, such as
    #    "Jan Weekend HS0". Our converted time must agree with every label.
    label = table["ValueName"].str.split(" ", expand=True)
    same_month = label[0] == table["local"].dt.strftime("%b")
    same_hour = label[2] == "HS" + table["local"].dt.hour.astype(str)
    if not (same_month & same_hour).all():
        raise ValueError("our San Diego time does not match SDG&E's labels")

    # 5. Put generation and delivery side by side, one row per hour.
    table["part"] = table["RIN"].str[:9].map(PARTS)
    if table["part"].isna().any():
        raise ValueError("found a RIN that is not generation or delivery")
    wide = table.pivot(index="timestamp_utc", columns="part", values="Value")
    if wide.isna().any().any():
        raise ValueError("an hour is missing its generation or delivery credit")
    check_hours(wide.index, year, f"export credits, vintage {vintage}")

    # 6. Store both clocks without a time zone tag, so SQL reads them plainly.
    local = wide.index.tz_convert(LOCAL_ZONE).tz_localize(None)
    return pd.DataFrame(
        {
            "timestamp_utc": wide.index.tz_localize(None),
            "timestamp_local": local,
            "vintage": vintage,
            "generation_credit_per_kwh": wide["generation_credit_per_kwh"].to_numpy(),
            "delivery_credit_per_kwh": wide["delivery_credit_per_kwh"].to_numpy(),
        }
    )


def label_hours(local):
    """SDG&E's price labels: month, weekend or holiday, and hour."""
    dates = local.dt.date
    days_off = set().union(*[holidays(year) for year in local.dt.year.unique()])
    return pd.DataFrame(
        {
            "month": local.dt.month,
            "day_off": (local.dt.day_of_week >= 5) | dates.isin(days_off),
            "hour": local.dt.hour,
        }
    )


def credits_on_calendar(credits, hours):
    """Put one year's export credits on another year's calendar.

    SDG&E sets one price per month, day type and hour, so the prices can move
    to any year without mixing up weekdays and weekends.
    """
    values = ["generation_credit_per_kwh", "delivery_credit_per_kwh"]
    labels = ["month", "day_off", "hour"]
    source = label_hours(credits["timestamp_local"]).join(credits[values])
    groups = source.groupby(labels)[values]
    if (groups.nunique() > 1).any().any():
        raise ValueError("a label has more than one price")
    table = groups.first().reset_index()

    target = hours[["timestamp_utc", "timestamp_local"]].reset_index(drop=True)
    target = target.join(label_hours(target["timestamp_local"]))
    moved = target.merge(table, on=labels, how="left", validate="many_to_one")
    if moved[values].isna().any().any():
        raise ValueError("an hour has no export credit")
    return moved.drop(columns=labels)
