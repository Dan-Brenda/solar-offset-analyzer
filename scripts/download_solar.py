"""Ask PVWatts for hourly solar production and build solar_hourly.

Needs PVWATTS_API_KEY in .env. The key is never printed or saved.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\download_solar.py
"""

import hashlib
import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.solar import tidy_solar  # noqa: E402

YEAR = 2026
RAW = ROOT / "data" / "raw" / "pvwatts" / "miramar_5kw_south_tilt20.json"
OUTPUT = ROOT / "data" / "processed" / "solar_hourly.parquet"
URL = "https://developer.nlr.gov/api/pvwatts/v8.json"

SYSTEM = {
    # Miramar, the weather station ResStock used for the sample home.
    "lat": 32.87,
    "lon": -117.15,
    "system_capacity": 5,  # kW of panels
    "azimuth": 180,  # facing south
    "tilt": 20,  # degrees
    "array_type": 1,  # fixed on a roof
    "module_type": 0,  # standard panels
    "losses": 14,  # percent
    "timeframe": "hourly",
}

# Fingerprint (SHA-256) of the 8,760 hourly values we checked.
SHA256 = "a72dcee856895d1dbf0673ef8f00ad0590bc04247232d1ff530d86a642f84a24"


def ask_pvwatts():
    load_dotenv(ROOT / ".env")
    key = os.getenv("PVWATTS_API_KEY", "").strip()
    if not key:
        sys.exit("STOP: PVWATTS_API_KEY is empty in .env")
    print("Asking PVWatts ...")
    try:
        response = requests.get(URL, params={**SYSTEM, "api_key": key}, timeout=60)
    except requests.RequestException as error:
        # Print only the error type. The full message can contain the key.
        sys.exit(f"STOP: no connection ({type(error).__name__})")
    if response.status_code != 200:
        sys.exit(f"STOP: PVWatts answered HTTP {response.status_code}")
    answer = response.json()
    if answer["errors"]:
        sys.exit("STOP: PVWatts reported a problem with the request")
    # Leave out the echo of our request, so nothing private can be saved.
    answer.pop("inputs", None)
    return answer


def main():
    RAW.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        RAW.write_text(json.dumps(ask_pvwatts()), encoding="utf-8")
    answer = json.loads(RAW.read_text(encoding="utf-8"))

    hourly = json.dumps(answer["outputs"]["ac"]).encode()
    if hashlib.sha256(hourly).hexdigest() != SHA256:
        sys.exit(
            "STOP: these are not the hourly values we checked. PVWatts may have "
            "changed its model or weather data."
        )

    table = tidy_solar(answer, SYSTEM["system_capacity"], YEAR)
    ours = table["kwh_produced"].sum()
    theirs = answer["outputs"]["ac_annual"]
    if abs(ours - theirs) > 0.001:
        sys.exit(f"STOP: our total is {ours:.3f} kWh, PVWatts says {theirs:.3f}")
    print(f"PASS  yearly total matches PVWatts: {ours:,.1f} kWh")
    print(f"PASS  5 kW system, year {YEAR}: {len(table):,} hours")

    table.to_parquet(OUTPUT, index=False)
    print(f"\nSaved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
