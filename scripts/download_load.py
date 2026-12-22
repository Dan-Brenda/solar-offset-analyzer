"""Download the sample home's electricity use and build load_hourly.

The home is a computer model from NREL's ResStock, not a real household.
scripts/choose_home.py shows how it was chosen.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\download_load.py
"""

import hashlib
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.load import TOTAL_KWH, tidy_load  # noqa: E402

HOME_ID = 98825
YEAR = 2026
RAW = ROOT / "data" / "raw" / "resstock" / f"{HOME_ID}-0.parquet"
OUTPUT = ROOT / "data" / "processed" / "load_hourly.parquet"
URL = (
    "https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/"
    "end-use-load-profiles-for-us-building-stock/2025/resstock_amy2018_release_1/"
    f"timeseries_individual_buildings/by_state/upgrade=0/state=CA/{HOME_ID}-0.parquet"
)
SHA256 = "9ce0bf5e857b620022391a78f1835836437a063af6280301149257976cb0a1cd"


def main():
    RAW.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        print(f"Downloading home {HOME_ID} ...")
        response = requests.get(URL, timeout=180)
        response.raise_for_status()
        RAW.write_bytes(response.content)
    if hashlib.sha256(RAW.read_bytes()).hexdigest() != SHA256:
        sys.exit(
            f"STOP: {RAW.name} is not the file we checked. It may have been "
            "replaced, or the download was cut off."
        )

    raw = pd.read_parquet(RAW, columns=["timestamp", TOTAL_KWH])
    table = tidy_load(raw, YEAR)

    before = raw[TOTAL_KWH].astype("float64").sum()
    after = table["kwh_used"].sum()
    if abs(before - after) > 0.001:
        sys.exit(f"STOP: {before:.3f} kWh went in and {after:.3f} kWh came out")
    print(f"PASS  no energy lost: {after:,.1f} kWh in the year")
    print(f"PASS  home {HOME_ID}, year {YEAR}: {len(table):,} hours")

    table.to_parquet(OUTPUT, index=False)
    print(f"\nSaved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
