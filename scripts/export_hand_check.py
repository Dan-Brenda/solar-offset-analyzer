"""Write July's hourly use to a CSV for the hand calculation in Excel.

The file has only the time and the kWh, with no prices and no periods, so the
hand calculation does not lean on the code it is checking.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\export_hand_check.py
"""

from pathlib import Path

import pandas as pd

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"

use = pd.read_parquet(PROCESSED / "load_hourly.parquet")
july = use[use["timestamp_local"].dt.month == 7]
path = PROCESSED / "hand_check_july.csv"
july[["timestamp_local", "kwh_used"]].to_csv(path, index=False)
print(f"Saved {len(july)} hours to {path}")
