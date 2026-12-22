"""Download SDG&E's export pricing files and build export_credit_hourly.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\download_exports.py
"""

import hashlib
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.exports import read_export_zip, tidy_exports  # noqa: E402

RAW = ROOT / "data" / "raw" / "sdge_exports"
OUTPUT = ROOT / "data" / "processed" / "export_credit_hourly.parquet"
SITE = "https://www.sdge.com/sites/default/files/"

# The fingerprint (SHA-256) of each file we checked. If SDG&E replaces a file,
# the fingerprint changes and the script stops, so rates never change silently.
FILES = {
    2026: {
        "url": SITE + "LY2026%20NBT%20Pricing%20Upload%20MIDAS%20_1.zip",
        "sha256": "688e8d741a2e5326ebf368ae6b1e2f59742b82b831fa356744ce39b3b57d5356",
        "years": [2026, 2027],
    },
    2027: {
        "url": SITE + "Legacy2027ExportPricing_0.zip",
        "sha256": "7e41fa7573e4009b9638dd90d3c1fb647372426ec81758a2d21532f6007fa43d",
        "years": [2027],
    },
}


def download(vintage, info):
    path = RAW / f"sdge_export_vintage_{vintage}.zip"
    if not path.exists():
        print(f"Downloading vintage {vintage} ...")
        response = requests.get(info["url"], timeout=180)
        response.raise_for_status()
        path.write_bytes(response.content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
        sys.exit(
            f"STOP: {path.name} is not the file we checked. SDG&E may have "
            "replaced it, or the download was cut off."
        )
    return path


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    tables = []
    for vintage, info in FILES.items():
        raw = read_export_zip(download(vintage, info))
        for year in info["years"]:
            table = tidy_exports(raw, vintage, year)
            print(f"PASS  vintage {vintage}, year {year}: {len(table):,} hours")
            tables.append(table)

    pd.concat(tables, ignore_index=True).to_parquet(OUTPUT, index=False)
    print(f"\nSaved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
