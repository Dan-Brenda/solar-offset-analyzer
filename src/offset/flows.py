"""Split each hour's power into used at home, exported and imported."""

import pandas as pd


def solar_flows(use, solar, scenario):
    """Return one row per hour with the energy flows.

    Solar feeds the home first. Extra solar goes to the grid (exported). Any
    use that solar does not cover comes from the grid (imported).
    """
    hours = use.merge(
        solar, on=["timestamp_utc", "timestamp_local"], validate="one_to_one"
    )
    if len(hours) != len(use) or len(hours) != len(solar):
        raise ValueError("home use and solar do not cover the same hours")

    load = hours["kwh_used"]
    made = hours["kwh_produced"]
    self_used = pd.concat([load, made], axis=1).min(axis=1)
    return pd.DataFrame(
        {
            "scenario": scenario,
            "timestamp_utc": hours["timestamp_utc"],
            "timestamp_local": hours["timestamp_local"],
            "kwh_used": load,
            "kwh_produced": made,
            "self_used": self_used,
            "exported": made - self_used,
            "imported": load - self_used,
            # A battery changes these. Without one they stay at zero.
            "charged": 0.0,
            "discharged": 0.0,
            "battery_soc": 0.0,
        }
    )
