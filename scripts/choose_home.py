"""Show how the sample home was chosen from ResStock's San Diego homes.

The rule: take owner-occupied houses in the city of San Diego with gas heat,
central air, and no pool, solar or electric car. Then pick the one whose yearly
use is closest to the middle (median) of that group.

This downloads a 55 MB file the first time. Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\choose_home.py
"""

import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.homes import HOME_LIST_URL, RULE  # noqa: E402

RAW = ROOT / "data" / "raw" / "resstock"
YEARLY = "out.electricity.total.energy_consumption..kwh"


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / "CA_upgrade0.parquet"
    if not path.exists():
        print("Downloading the list of California homes ...")
        response = requests.get(HOME_LIST_URL, timeout=600)
        response.raise_for_status()
        path.write_bytes(response.content)

    homes = pd.read_parquet(path).reset_index()
    for column, value in RULE.items():
        homes = homes[homes[column] == value]
        print(f"{len(homes):>6,} homes left after {column} = {value}")

    median = homes[YEARLY].median()
    gap = (homes[YEARLY] - median).abs().round(3)
    # With an even count, two homes tie around the median. Take the lower ID.
    best = homes.assign(gap=gap).sort_values(["gap", "bldg_id"]).iloc[0]
    print(f"\nMedian yearly use: {median:,.0f} kWh")
    print(f"Chosen home: {best['bldg_id']}, {best[YEARLY]:,.0f} kWh a year")


if __name__ == "__main__":
    main()
