"""Run one solar case from start to finish, and save its tables."""

import pandas as pd

from offset.battery import add_battery
from offset.bill import bill_lines, monthly_totals
from offset.credits import credit_ledger
from offset.flows import solar_flows


def solar_case(
    use, solar, prices, export_credits, daily_charges, scenario, battery=False
):
    """Return the hourly flows, credit ledger, bill lines and monthly bills."""
    flows = solar_flows(use, solar, scenario)
    if battery:
        flows = add_battery(flows, scenario)
    ledger = credit_ledger(flows, prices, export_credits)
    ledger.insert(0, "scenario", scenario)
    imports = flows[["timestamp_utc", "imported"]].rename(columns={"imported": "kwh"})
    lines = bill_lines(imports, prices, daily_charges, ledger)
    lines.insert(0, "scenario", scenario)
    return flows, ledger, lines, monthly_totals(lines, scenario)


def save_case(folder, scenario, case):
    """Swap this scenario's rows in the four tables and keep the others."""
    names = ["flows_hourly", "credit_ledger", "bill_lines", "bill_monthly"]
    for name, new in zip(names, case):
        path = folder / f"{name}.parquet"
        if path.exists():
            old = pd.read_parquet(path)
            old = old[old["scenario"] != scenario]
            if len(old):
                new = pd.concat([old, new], ignore_index=True)
        new.to_parquet(path, index=False)
