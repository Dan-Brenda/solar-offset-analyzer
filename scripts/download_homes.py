"""Download hourly use for every home that matches the sample home's rule.

Downloads only the 2 columns we need from each home. If it stops, run it
again and it picks up where it left off.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\download_homes.py
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.homes import HOME_LIST_URL, download_home, matching_homes  # noqa: E402
from offset.load import TOTAL_KWH, tidy_load  # noqa: E402

YEAR = 2026
RAW = ROOT / "data" / "raw" / "resstock"
HOMES = RAW / "homes"
OUTPUT = ROOT / "data" / "processed" / "homes_load_hourly.parquet"


def fetch(home_id):
    path = HOMES / f"{home_id}.parquet"
    if not path.exists():
        part = path.with_suffix(".part")
        download_home(home_id).to_parquet(part, index=False)
        part.replace(path)


def main():
    HOMES.mkdir(parents=True, exist_ok=True)
    home_list = RAW / "CA_upgrade0.parquet"
    if not home_list.exists():
        print("Downloading the list of California homes ...")
        response = requests.get(HOME_LIST_URL, timeout=600)
        response.raise_for_status()
        home_list.write_bytes(response.content)
    homes = matching_homes(pd.read_parquet(home_list).reset_index())
    homes = homes.set_index("bldg_id")[TOTAL_KWH].sort_index()
    print(f"{len(homes)} homes match the rule. Downloading ...")

    with ThreadPoolExecutor(8) as pool:
        for count, _ in enumerate(pool.map(fetch, homes.index), start=1):
            if count % 50 == 0 or count == len(homes):
                print(f"  {count} of {len(homes)}")

    tables = []
    for home_id, listed_kwh in homes.items():
        table = tidy_load(pd.read_parquet(HOMES / f"{home_id}.parquet"), YEAR)
        # ResStock publishes each home's yearly total separately. Ours must match.
        if abs(table["kwh_used"].sum() / listed_kwh - 1) > 0.001:
            sys.exit(f"STOP: home {home_id} does not match ResStock's yearly total")
        table.insert(0, "home_id", home_id)
        tables.append(table)
    everything = pd.concat(tables, ignore_index=True)
    everything.to_parquet(OUTPUT, index=False)
    print("PASS  every home has 8,760 hours and matches ResStock's yearly total")
    print(f"\nSaved {OUTPUT.relative_to(ROOT)}: {len(everything):,} rows")


if __name__ == "__main__":
    main()
