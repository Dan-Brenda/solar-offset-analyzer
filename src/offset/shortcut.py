"""The shortcut free solar calculators use, and why it differs from the model.

The shortcut needs only four numbers for the whole year:
    savings = solar x share used at home x price of power
            + solar x share exported     x export price
"""


def shortcut_savings(made, self_use_share, price, export_price):
    """Yearly savings from the shortcut, in dollars."""
    used_at_home = made * self_use_share
    exported = made - used_at_home
    return used_at_home * price + exported * export_price


def explain_gap(made, guess, actual):
    """Swap the shortcut's guesses for the model's values, one at a time.

    guess and actual are dicts with self_use_share, price and export_price.
    Returns (step, savings after the step, change) rows. The order of the
    swaps changes the size of each step, but not the start or the end.
    """
    values = dict(guess)
    savings = shortcut_savings(made, **values)
    rows = [("Shortcut", savings, 0.0)]
    for name in ["self_use_share", "price", "export_price"]:
        values[name] = actual[name]
        new = shortcut_savings(made, **values)
        rows.append((name, new, new - savings))
        savings = new
    return rows
