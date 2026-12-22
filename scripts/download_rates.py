"""Download SDG&E's 2026 rate sheets and build import_price_hourly.

The prices are in data/rates/sdge_energy_rates_2026.csv, copied from these PDFs.
The PDFs are downloaded so anyone can compare the two.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\download_rates.py
"""

import hashlib
import sys
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.rates import hourly_prices, read_energy_rates  # noqa: E402

RAW = ROOT / "data" / "raw" / "sdge_rates"
RATES = ROOT / "data" / "rates" / "sdge_energy_rates_2026.csv"
OUTPUT = ROOT / "data" / "processed" / "import_price_hourly.parquet"
SITE = "https://www.sdge.com/sites/default/files/regulatory/"
YEAR = 2026

# File name and fingerprint (SHA-256) of each sheet the prices were copied from.
SHEETS = {
    "1-1-26 Schedule TOU-DR1 Total Rates Table.pdf":
        "1dff3c51ab2383dd7c3a57445cbd230111002cda84e36e6ff3e82923b69f9ef4",
    "4-1-26 Schedule TOU-DR1 Total Rates Table.pdf":
        "0c589c531323972ab7357a244834fb78a6dce7d2cc698087d1d24c26240f8da2",
    "6-1-26 Schedule TOU-DR1 Total Rates Table.pdf":
        "c998a29f4585c89f0cc78b0614abefbe1caccef9875de024a2477f7b0fc39ced",
    "8-1-26 Schedule TOU-DR1 Total Rates Table.pdf":
        "e99e3875990a4968db0fef661687d667f96d7675b5cfb035aa9f2aa2b9fe9950",
    "1-1-26 Schedule EV-TOU-5 Total Rates Table.pdf":
        "14cd8899b1a0df0a99e6fe49e452e465116bb84be863b4c14d3c47ce3672eac6",
    "4-1-26 Schedule EV-TOU-5 Total Rates Table.pdf":
        "701e6ed9566ede8364da1e9e71935260ec4b5d01bd91a6b32c12641d51651814",
    "6-1-26 Schedule EV-TOU-5 Total Rates Table.pdf":
        "8054ad0b35bba4bb870d180034e4b96de5dec2d4bff67e44f37586a154f962d2",
    "8-1-26 Schedule EV-TOU-5 Total Rates Table.pdf":
        "19d38eef4ce84e184c93b8c913c4b6f8ffbb3c35b3c17dff10f3e01e710ecc95",
}


def download(name, sha256):
    path = RAW / name
    if not path.exists():
        response = requests.get(SITE + quote(name), timeout=60)
        response.raise_for_status()
        path.write_bytes(response.content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        sys.exit(
            f"STOP: {name} is not the sheet we copied. SDG&E may have replaced "
            "it, or the download was cut off."
        )
    print(f"PASS  {name}")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    for name, sha256 in SHEETS.items():
        download(name, sha256)

    energy_rates = read_energy_rates(RATES)
    print(f"PASS  {len(energy_rates)} prices add up to SDG&E's printed totals")

    tables = []
    for rate in ["TOU-DR1", "EV-TOU-5"]:
        table = hourly_prices(energy_rates, rate, YEAR)
        print(f"PASS  {rate}, year {YEAR}: {len(table):,} hours")
        tables.append(table)
    pd.concat(tables, ignore_index=True).to_parquet(OUTPUT, index=False)
    print(f"\nSaved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
