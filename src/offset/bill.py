"""Work out monthly electric bills from hourly use and hourly prices.

A bill has up to five kinds of lines:
1. Energy: kWh in each time-of-use period times that period's price.
2. Baseline credit: money back on the first part of the month's use (TOU-DR1).
3. Base Services Charge: a fixed amount per day.
4. Export credits: money off for solar sent to the grid (solar homes only).
5. City of San Diego franchise fee: a percentage of everything above.
"""

import pandas as pd

# Baseline allowance in kWh per day: Coastal zone, gas heat ("Basic").
# Schedule TOU-DR1, Sheet 9, effective September 30, 2026.
BASELINE_PER_DAY = {"summer": 9.0, "winter": 9.2}

# The credit covers use up to 130% of the baseline allowance.
BASELINE_SHARE = 1.30

# City of San Diego franchise fee differential.
# Schedule TOU-DR1, Sheet 6, and Schedule EV-TOU-5, Sheet 7.
FRANCHISE_FEE = 0.0578

KEYS = ["rate", "month"]


def cents(amount):
    """Round to the nearest cent, with half a cent rounding away from zero.

    Python's round() sends half a cent to the even cent. Excel does not, so
    this matches Excel's ROUND.
    """
    sign = -1 if amount < 0 else 1
    return sign * int(abs(amount) * 100 + 0.5 + 1e-7) / 100


def bill_lines(use, prices, daily_charges, ledger=None):
    """Return every line of every monthly bill.

    use:           timestamp_utc, kwh (power bought from the grid)
    prices:        the import_price_hourly table
    daily_charges: Base Services Charge and baseline credit by date
    ledger:        export credits used each month (solar homes only)
    """
    hours = prices.merge(use, on="timestamp_utc", validate="many_to_one")
    if len(hours) != len(prices):
        raise ValueError("some hours of use have no price, or the reverse")
    hours["month"] = hours["timestamp_local"].dt.month
    year = int(hours["timestamp_local"].dt.year.iloc[0])

    lines = []
    for (rate, month), group in hours.groupby(KEYS):
        first_day = pd.Timestamp(year, month, 1)
        days = first_day.days_in_month
        season = group["season"].iloc[0]
        rules = daily_charges[
            (daily_charges["rate"] == rate)
            & (pd.to_datetime(daily_charges["start_date"]) <= first_day)
            & (pd.to_datetime(daily_charges["end_date"]) >= first_day)
        ]
        if len(rules) != 1:
            raise ValueError(f"expected 1 set of daily charges for {rate}, month {month}")
        rules = rules.iloc[0]
        subtotal = 0.0

        def add(line, quantity, unit, price):
            amount = cents(quantity * price)
            lines.append((rate, month, line, quantity, unit, price, amount))
            return amount

        # 1. Energy. A period has one price all month, because SDG&E's 2026
        #    price changes all fall on the first of a month.
        for period, part in group.groupby("tou_period"):
            if part["price_per_kwh"].nunique() != 1:
                raise ValueError(f"{period} has two prices in month {month}")
            price = part["price_per_kwh"].iloc[0]
            subtotal += add(period, part["kwh"].sum(), "kWh", price)

        # 2. Baseline credit, on use up to 130% of the allowance.
        if rules["baseline_credit_per_kwh"] != 0:
            limit = BASELINE_PER_DAY[season] * days * BASELINE_SHARE
            credited = min(group["kwh"].sum(), limit)
            subtotal += add(
                "baseline_credit", credited, "kWh", rules["baseline_credit_per_kwh"]
            )

        # 3. Base Services Charge.
        subtotal += add(
            "base_services_charge", days, "days", rules["base_services_charge_per_day"]
        )

        # 4. Export credits. The ledger has already limited them.
        if ledger is not None:
            for entry in ledger[ledger["month"] == month].itertuples():
                subtotal += add(f"{entry.kind}_credit", entry.used, "$", -1.0)

        # 5. Franchise fee on everything above.
        add("franchise_fee", round(subtotal, 2), "$", FRANCHISE_FEE)

    return pd.DataFrame(
        lines, columns=["rate", "month", "line", "quantity", "unit", "price", "amount"]
    )


def monthly_totals(lines, scenario):
    """Add the lines up to one row per month and rate."""
    group_of = {
        "on_peak": "energy_charges",
        "off_peak": "energy_charges",
        "super_off_peak": "energy_charges",
        "baseline_credit": "baseline_credit",
        "base_services_charge": "fixed_charges",
        "generation_credit": "export_credits",
        "delivery_credit": "export_credits",
        "franchise_fee": "franchise_fee",
    }
    columns = [
        "energy_charges",
        "baseline_credit",
        "fixed_charges",
        "export_credits",
        "franchise_fee",
    ]
    table = (
        lines.assign(column=lines["line"].map(group_of))
        .pivot_table(index=KEYS, columns="column", values="amount", aggfunc="sum")
        .reindex(columns=columns)
        .fillna(0.0)
        .round(2)
    )
    kwh = lines[lines["line"].isin(["on_peak", "off_peak", "super_off_peak"])]
    table.insert(0, "kwh", kwh.groupby(KEYS)["quantity"].sum())
    table["total"] = table[columns].sum(axis=1).round(2)
    table = table.reset_index()
    table.insert(0, "scenario", scenario)
    return table
