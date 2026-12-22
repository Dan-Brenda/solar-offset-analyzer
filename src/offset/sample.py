"""Run the model on the sample home, using only files that are in the repo.

The public app uses this. It never reads data/raw, data/processed or a key.
"""

from pathlib import Path

import pandas as pd

from offset.bill import bill_lines, monthly_totals
from offset.scenario import solar_case
from offset.shortcut import shortcut_savings

DATA = Path(__file__).resolve().parents[2] / "data"
SAMPLE = DATA / "sample"
TIMES = ["timestamp_utc", "timestamp_local"]
OLD_RATE, SOLAR_RATE = "TOU-DR1", "EV-TOU-5"


def read_sample():
    """Read the hourly tables, daily charges and calculator settings."""
    return {
        "hours": pd.read_parquet(SAMPLE / "app_hours.parquet"),
        "prices": pd.read_parquet(SAMPLE / "app_prices.parquet"),
        "daily": pd.read_csv(DATA / "rates" / "sdge_daily_charges_2026.csv"),
        "guess": pd.read_csv(DATA / "rates" / "calculator_assumptions.csv").iloc[0],
    }


def bills_without_solar(sample):
    """Return the 12 bills on each rate, before any solar."""
    use = sample["hours"][["timestamp_utc", "kwh_used"]].rename(columns={"kwh_used": "kwh"})
    return monthly_totals(bill_lines(use, sample["prices"], sample["daily"]), "no solar")


def run_sample(sample, size_kw, battery):
    """Return the hourly flows and 12 bills for one system."""
    hours, prices = sample["hours"], sample["prices"]
    solar = hours[TIMES].assign(kwh_produced=hours["kwh_produced_5kw"] * size_kw / 5)
    credits = hours[TIMES + ["generation_credit_per_kwh", "delivery_credit_per_kwh"]]
    flows, _, _, monthly = solar_case(
        hours[TIMES + ["kwh_used"]],
        solar,
        prices[prices["rate"] == SOLAR_RATE],
        credits,
        sample["daily"],
        "app",
        battery,
    )
    return flows, monthly


def quick_guess(sample, bill_before, kwh_made):
    """What the average-bill shortcut would say for the same solar."""
    guess = sample["guess"]
    average_price = bill_before / sample["hours"]["kwh_used"].sum()
    return shortcut_savings(
        kwh_made, guess["self_use_share"], average_price, guess["export_price_per_kwh"]
    )
