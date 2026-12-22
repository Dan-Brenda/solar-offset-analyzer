"""Compare the shortcut with the model, and test two what-if changes.

Run from the repo folder, after scripts\\build_solar.py:
    .\\.venv\\Scripts\\python.exe scripts\\build_comparison.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.bill import FRANCHISE_FEE, bill_lines, monthly_totals  # noqa: E402
from offset.exports import credits_on_calendar  # noqa: E402
from offset.scenario import solar_case  # noqa: E402
from offset.shortcut import explain_gap, shortcut_savings  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
RATES = ROOT / "data" / "rates"
PRICE_COLUMNS = [
    "price_per_kwh",
    "generation_per_kwh",
    "delivery_per_kwh",
    "nonbypassable_per_kwh",
]


def read(name):
    return pd.read_parquet(PROCESSED / f"{name}.parquet")


def run_case(name, use, solar, prices, credits, daily):
    """Bills before, after the rate switch, and after solar, for one case."""
    kwh = use[["timestamp_utc", "kwh_used"]].rename(columns={"kwh_used": "kwh"})
    base = monthly_totals(bill_lines(kwh, prices, daily), name)
    year = base.groupby("rate")["total"].sum()
    ev = prices[prices["rate"] == "EV-TOU-5"]
    _, ledger, _, bills = solar_case(use, solar, ev, credits, daily, name)
    before, switched = year["TOU-DR1"], year["EV-TOU-5"]
    after = bills["total"].sum()
    left_over = ledger.groupby("kind")["closing"].last().sum()
    return {
        "case": name,
        "before": round(before, 2),
        "after_rate_switch": round(switched, 2),
        "after_solar": round(after, 2),
        "rate_switch_saves": round(before - switched, 2),
        "solar_saves": round(switched - after, 2),
        "total_saves": round(before - after, 2),
        "credits_earned": round(ledger["earned"].sum(), 2),
        "credits_used": round(ledger["used"].sum(), 2),
        "credits_left_over": round(left_over, 2),
    }


def main():
    use = read("load_hourly")
    solar = read("solar_hourly")
    solar = solar[solar["system_kw"] == 5]
    prices = read("import_price_hourly")
    credits = read("export_credit_hourly")
    daily = pd.read_csv(RATES / "sdge_daily_charges_2026.csv")

    def export_prices(vintage, year):
        chosen = credits[
            (credits["vintage"] == vintage)
            & (credits["timestamp_local"].dt.year == year)
        ].reset_index(drop=True)
        return credits_on_calendar(chosen, use)

    # Question 7: what if?
    higher_prices, higher_daily = prices.copy(), daily.copy()
    higher_prices[PRICE_COLUMNS] = (prices[PRICE_COLUMNS] * 1.05).round(5)
    daily_columns = ["base_services_charge_per_day", "baseline_credit_per_kwh"]
    higher_daily[daily_columns] = (daily[daily_columns] * 1.05).round(5)

    base_credits = export_prices(2026, 2026)
    cases = [
        ("Base: 2026 vintage, 2026 credits", prices, base_credits, daily),
        ("2026 vintage, 2027 credits", prices, export_prices(2026, 2027), daily),
        ("2027 vintage, 2027 credits", prices, export_prices(2027, 2027), daily),
        ("Rates 5% higher", higher_prices, base_credits, higher_daily),
    ]
    sensitivity = pd.DataFrame(
        [run_case(name, use, solar, p, c, d) for name, p, c, d in cases]
    )
    sensitivity.to_parquet(PROCESSED / "sensitivity.parquet", index=False)
    base = sensitivity.iloc[0]

    # Question 6: the shortcut against the model.
    made = solar["kwh_produced"].sum()
    average_price = base["before"] / use["kwh_used"].sum()
    methods = pd.read_csv(RATES / "calculator_assumptions.csv")
    methods["price_per_kwh"] = methods["price_per_kwh"].fillna(average_price)
    methods["savings"] = [
        round(
            shortcut_savings(
                made, m.self_use_share, m.price_per_kwh, m.export_price_per_kwh
            ),
            2,
        )
        for m in methods.itertuples()
    ]
    methods["model_total"] = base["total_saves"]
    methods["model_solar_only"] = base["solar_saves"]
    methods.to_parquet(PROCESSED / "method_gap.parquet", index=False)

    # Why the average-bill shortcut differs.
    flows = read("flows_hourly")
    flows = flows[flows["scenario"] == "solar 5 kW"]
    kept, exported = flows["self_used"].sum(), flows["exported"].sum()
    from_exports = base["credits_used"] * (1 + FRANCHISE_FEE)
    actual = {
        "self_use_share": kept / made,
        "price": (base["solar_saves"] - from_exports) / kept,
        "export_price": from_exports / exported,
    }
    first = methods.iloc[0]
    guess = {
        "self_use_share": first["self_use_share"],
        "price": first["price_per_kwh"],
        "export_price": first["export_price_per_kwh"],
    }
    steps = explain_gap(made, guess, actual)
    last = steps[-1][1]
    switch = base["rate_switch_saves"]
    steps.append(("rate_switch", last + switch, switch))
    why = pd.DataFrame(steps, columns=["step", "savings", "change"])
    why["shortcut_value"] = [None, *guess.values(), None]
    why["model_value"] = [None, *actual.values(), None]
    why.to_parquet(PROCESSED / "gap_steps.parquet", index=False)

    print("Question 6: yearly savings, same 5 kW system")
    columns = ["method", "self_use_share", "price_per_kwh", "export_price_per_kwh", "savings"]
    print(methods[columns].round(3).to_string(index=False))
    print(f"Model, solar and rate switch: ${base['total_saves']:,.2f}")
    print(f"Model, solar only:            ${base['solar_saves']:,.2f}")
    print("\nWhy the average-bill shortcut differs")
    print(why.round(3).to_string(index=False))
    print("\nQuestion 7: what if?")
    print(sensitivity.T.to_string(header=False))


if __name__ == "__main__":
    main()
