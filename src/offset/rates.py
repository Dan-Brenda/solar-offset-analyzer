"""Work out the price of grid power for every hour of the year.

Three questions decide the price of an hour:
1. Which SDG&E rate sheet was in effect that day?
2. Is it summer or winter?
3. Is it on-peak, off-peak or super off-peak?
"""

from datetime import date

import pandas as pd

from offset.load import LOCAL_ZONE, check_hours, expected_hours

# SDG&E made weekday 10 a.m. to 2 p.m. super off-peak all year from this date.
# Before it, that window was super off-peak only in March and April.
MIDDAY_CHANGE = date(2026, 5, 1)

# Charges that export credits can never pay for.
NONBYPASSABLE = [
    "public_purpose_per_kwh",
    "nuclear_decommissioning_per_kwh",
    "competition_transition_per_kwh",
    "wildfire_and_dwr_per_kwh",
]

# The parts that add up to SDG&E's delivery subtotal.
DELIVERY_PARTS = [
    "transmission_per_kwh",
    "distribution_per_kwh",
    "public_purpose_per_kwh",
    "nuclear_decommissioning_per_kwh",
    "competition_transition_per_kwh",
    "local_generation_per_kwh",
    "reliability_per_kwh",
    "rate_adjustment_per_kwh",
]


def nth_weekday(year, month, weekday, n):
    """Date of the nth weekday in a month. Monday is 0."""
    first = date(year, month, 1)
    day = 1 + (weekday - first.weekday()) % 7 + 7 * (n - 1)
    return date(year, month, day)


def holidays(year):
    """SDG&E's time-of-use holidays, from Electric Rule 1."""
    monday, thursday = 0, 3
    last_monday_in_may = max(
        date(year, 5, day) for day in range(25, 32) if date(year, 5, day).weekday() == monday
    )
    days = [
        date(year, 1, 1),
        nth_weekday(year, 2, monday, 3),
        last_monday_in_may,
        date(year, 7, 4),
        nth_weekday(year, 9, monday, 1),
        date(year, 11, 11),
        nth_weekday(year, 11, thursday, 4),
        date(year, 12, 25),
    ]
    # A holiday on a Sunday also makes the Monday a holiday. Saturday changes nothing.
    mondays = [date.fromordinal(d.toordinal() + 1) for d in days if d.weekday() == 6]
    return set(days + mondays)


def season(day):
    """Summer is June 1 to October 31."""
    return "summer" if 6 <= day.month <= 10 else "winter"


def tou_period(day, hour, holiday_dates):
    """The time-of-use period for one hour. TOU-DR1 and EV-TOU-5 share these."""
    if 16 <= hour < 21:
        return "on_peak"
    if day.weekday() >= 5 or day in holiday_dates:
        return "super_off_peak" if hour < 14 else "off_peak"
    if hour < 6:
        return "super_off_peak"
    midday_is_cheap = day >= MIDDAY_CHANGE or day.month in (3, 4)
    if 10 <= hour < 14 and midday_is_cheap:
        return "super_off_peak"
    return "off_peak"


def read_energy_rates(path):
    """Read the rate sheet values and check that they add up to SDG&E's totals."""
    rates = pd.read_csv(path)
    delivery = rates[DELIVERY_PARTS].sum(axis=1).round(5)
    if not (delivery == rates["delivery_subtotal_per_kwh"]).all():
        raise ValueError("delivery parts do not add up to SDG&E's delivery subtotal")
    total = (
        rates["delivery_subtotal_per_kwh"]
        + rates["wildfire_and_dwr_per_kwh"]
        + rates["generation_per_kwh"]
    ).round(5)
    if not (total == rates["total_per_kwh"]).all():
        raise ValueError("the parts do not add up to SDG&E's total rate")
    return rates


def hourly_prices(energy_rates, rate, year):
    """Return one row per hour with the price on one rate."""
    # 1. List every hour, with its San Diego date and hour.
    utc = expected_hours(year)
    local = utc.tz_convert(LOCAL_ZONE)
    hours = pd.DataFrame(
        {
            "timestamp_utc": utc.tz_localize(None),
            "timestamp_local": local.tz_localize(None),
        }
    )

    # 2. Label each hour with its season and time-of-use period.
    holiday_dates = holidays(year)
    hours["season"] = [season(t.date()) for t in local]
    hours["tou_period"] = [tou_period(t.date(), t.hour, holiday_dates) for t in local]

    # 3. Match each hour to the rate sheet in effect that day.
    sheets = energy_rates[energy_rates["rate"] == rate].copy()
    sheets["start_date"] = pd.to_datetime(sheets["start_date"])
    sheets["end_date"] = pd.to_datetime(sheets["end_date"])
    matched = hours.merge(sheets, on=["season", "tou_period"])
    day = matched["timestamp_local"].dt.normalize()
    in_effect = (day >= matched["start_date"]) & (day <= matched["end_date"])
    matched = matched[in_effect].sort_values("timestamp_utc").reset_index(drop=True)
    check_hours(matched["timestamp_utc"].dt.tz_localize("UTC"), year, f"{rate} prices")

    # 4. Keep the price and the parts the solar bill will need.
    generation = matched["generation_per_kwh"]
    return pd.DataFrame(
        {
            "timestamp_utc": matched["timestamp_utc"],
            "timestamp_local": matched["timestamp_local"],
            "rate": rate,
            "season": matched["season"],
            "tou_period": matched["tou_period"],
            "price_per_kwh": matched["total_per_kwh"],
            "generation_per_kwh": generation,
            "delivery_per_kwh": (matched["total_per_kwh"] - generation).round(5),
            "nonbypassable_per_kwh": matched[NONBYPASSABLE].sum(axis=1).round(5),
        }
    )
