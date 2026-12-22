"""A home battery with one simple rule.

Charge from extra solar. Discharge from 4 to 9 p.m. to cover what the home
needs. Never charge from the grid, and never send battery power to the grid.
"""

# One common home battery (Tesla Powerwall 3 data sheet, North America).
CAPACITY_KWH = 13.5
MAX_CHARGE_KW = 5.0
MAX_DISCHARGE_KW = 11.5
EFFICIENCY = 0.89  # Share of the solar put in that comes back out.

START_HOUR, END_HOUR = 16, 21  # 4 to 9 p.m.


def add_battery(flows, scenario, capacity=CAPACITY_KWH):
    """Return the hourly flows with a battery added.

    battery_soc is the energy the battery can still deliver at the end of the
    hour. The 11% loss is taken when solar goes in.
    """
    table = flows.sort_values("timestamp_utc").reset_index(drop=True)
    table["scenario"] = scenario
    stored = 0.0
    charged, discharged, levels = [], [], []
    hours = table["timestamp_local"].dt.hour
    for extra, need, hour in zip(table["exported"], table["imported"], hours):
        # Charging: limited by extra solar, by power, and by the room left.
        room = (capacity - stored) / EFFICIENCY
        put_in = min(extra, MAX_CHARGE_KW, room)
        stored += put_in * EFFICIENCY
        # Discharging: limited by the home's need, by power, and by what is stored.
        take_out = 0.0
        if START_HOUR <= hour < END_HOUR:
            take_out = min(need, MAX_DISCHARGE_KW, stored)
            stored -= take_out
        # Clear tiny leftovers from computer arithmetic.
        stored = min(max(stored, 0.0), capacity)
        charged.append(put_in)
        discharged.append(take_out)
        levels.append(stored)
    table["charged"] = charged
    table["discharged"] = discharged
    table["battery_soc"] = levels
    table["exported"] = table["exported"] - table["charged"]
    table["imported"] = table["imported"] - table["discharged"]
    return table
