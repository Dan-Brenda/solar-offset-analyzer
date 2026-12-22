"""Track export credits month by month under SDG&E's Schedule NBT.

The rules, from Schedule NBT, Special Condition 3:
- Exports earn a generation credit and a delivery credit, valued by the hour.
- Generation credits only pay for generation charges on imported power.
- Delivery credits only pay for delivery charges on imported power.
- Credits never pay for non-bypassable charges or the Base Services Charge.
- Unused credits carry forward to later months.
"""

import pandas as pd

from offset.bill import cents


def credit_ledger(flows, prices, export_credits):
    """Return one row per month and kind of credit.

    flows:          hourly imported and exported kWh
    prices:         import_price_hourly for one rate
    export_credits: export_credit_hourly for one vintage
    """
    keys = ["timestamp_utc", "timestamp_local"]
    hours = flows.merge(prices, on=keys, validate="one_to_one").merge(
        export_credits, on=keys, validate="one_to_one"
    )
    if len(hours) != len(flows):
        raise ValueError("some hours have no price or no export credit")

    # What each kind of credit is allowed to pay for, hour by hour.
    imported = hours["imported"]
    hours["generation_charge"] = imported * hours["generation_per_kwh"]
    hours["delivery_charge"] = imported * (
        hours["delivery_per_kwh"] - hours["nonbypassable_per_kwh"]
    )
    # What each kind of credit earns, hour by hour.
    exported = hours["exported"]
    hours["generation_earned"] = exported * hours["generation_credit_per_kwh"]
    hours["delivery_earned"] = exported * hours["delivery_credit_per_kwh"]

    hours["month"] = hours["timestamp_local"].dt.month
    monthly = hours.drop(columns=keys).groupby("month").sum(numeric_only=True)

    rows = []
    for kind in ["generation", "delivery"]:
        balance = 0.0  # The year starts with no saved credits.
        for month, total in monthly.iterrows():
            opening = balance
            earned = cents(total[f"{kind}_earned"])
            charges = cents(total[f"{kind}_charge"])
            used = min(round(opening + earned, 2), charges)
            balance = round(opening + earned - used, 2)
            rows.append((month, kind, opening, earned, charges, used, balance))
    return pd.DataFrame(
        rows,
        columns=["month", "kind", "opening", "earned", "charges", "used", "closing"],
    )
