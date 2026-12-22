"""Run one solar case from start to finish."""

from offset.bill import bill_lines, monthly_totals
from offset.credits import credit_ledger
from offset.flows import solar_flows


def solar_case(use, solar, prices, export_credits, daily_charges, scenario):
    """Return the hourly flows, credit ledger, bill lines and monthly bills."""
    flows = solar_flows(use, solar, scenario)
    ledger = credit_ledger(flows, prices, export_credits)
    ledger.insert(0, "scenario", scenario)
    imports = flows[["timestamp_utc", "imported"]].rename(columns={"imported": "kwh"})
    lines = bill_lines(imports, prices, daily_charges, ledger)
    lines.insert(0, "scenario", scenario)
    return flows, ledger, lines, monthly_totals(lines, scenario)
