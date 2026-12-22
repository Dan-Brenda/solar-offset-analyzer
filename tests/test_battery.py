"""Battery tests with made-up numbers."""

import pandas as pd
import pytest

from offset.battery import CAPACITY_KWH, EFFICIENCY, add_battery
from offset.flows import solar_flows


def run(use, solar, start="2026-01-15 10:00", **options):
    """Run the battery over a few made-up hours."""
    local = pd.date_range(start, periods=len(use), freq="h")
    times = pd.DataFrame({"timestamp_utc": local + pd.Timedelta(hours=8), "timestamp_local": local})
    flows = solar_flows(times.assign(kwh_used=use), times.assign(kwh_produced=solar), "solar")
    return add_battery(flows, "battery", **options)


def test_charges_at_noon_and_helps_at_four():
    # 4 kWh of extra solar at 3 p.m., then the home needs 2 kWh at 4 p.m.
    table = run([0.0, 2.0], [4.0, 0.0], "2026-01-15 15:00")
    assert table["charged"].tolist() == [4.0, 0.0]
    assert table["discharged"].tolist() == [0.0, 2.0]
    assert table["imported"].tolist() == [0.0, 0.0]
    assert table["battery_soc"].iloc[-1] == pytest.approx(4.0 * 0.89 - 2.0)


def test_never_above_capacity_or_below_zero():
    # Far more solar than it can hold, then far more need than it can cover.
    table = run([0.0] * 6 + [9.0] * 5, [20.0] * 6 + [0.0] * 5)
    assert table["battery_soc"].max() == pytest.approx(CAPACITY_KWH)
    assert table["battery_soc"].min() >= 0
    assert table["discharged"].sum() == pytest.approx(CAPACITY_KWH)


def test_charging_power_is_limited():
    table = run([0.0], [12.0])
    assert table["charged"].iloc[0] == 5.0
    assert table["exported"].iloc[0] == 7.0


def test_only_discharges_from_four_to_nine():
    # Noon to midnight. The home needs 1 kWh every hour after noon.
    table = run([0.0] * 4 + [1.0] * 10, [5.0] * 4 + [0.0] * 10, "2026-01-15 12:00")
    hours = table.loc[table["discharged"] > 0, "timestamp_local"].dt.hour
    assert hours.tolist() == [16, 17, 18, 19, 20]


def test_never_charges_from_the_grid_or_sends_power_out():
    table = run([1.0, 1.0, 0.0], [0.0, 3.0, 0.0], "2026-01-15 15:00")
    assert table["charged"].tolist() == [0.0, 2.0, 0.0]
    # At 5 p.m. the home needs nothing, so the battery holds its energy.
    assert table["discharged"].iloc[2] == 0.0
    assert table["exported"].sum() == 0.0


def test_energy_balances_with_the_loss():
    table = run([1.0, 0.5, 3.0, 2.0], [6.0, 4.0, 1.0, 0.0], "2026-01-15 14:00")
    use = table["self_used"] + table["discharged"] + table["imported"]
    solar = table["self_used"] + table["charged"] + table["exported"]
    assert use.tolist() == pytest.approx(table["kwh_used"].tolist())
    assert solar.tolist() == pytest.approx(table["kwh_produced"].tolist())
    lost = table["charged"].sum() * (1 - EFFICIENCY)
    left = table["battery_soc"].iloc[-1]
    assert table["charged"].sum() == pytest.approx(table["discharged"].sum() + left + lost)


def test_no_battery_changes_nothing():
    table = run([1.0, 2.0], [3.0, 0.0], "2026-01-15 15:00", capacity=0.0)
    assert table["exported"].tolist() == [2.0, 0.0]
    assert table["imported"].tolist() == [0.0, 2.0]
