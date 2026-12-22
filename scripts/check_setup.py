"""Phase 0 check: are the packages installed and do both API keys work?

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\check_setup.py

The API answers are only used to test the keys. Nothing is saved.
"""

import importlib.metadata
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ["pandas", "pyarrow", "duckdb", "streamlit", "requests", "pytest"]


def report(ok, name, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    return ok


def check_package(name):
    try:
        return report(True, name, importlib.metadata.version(name))
    except importlib.metadata.PackageNotFoundError:
        return report(False, name, "not installed")


def check_api(name, key_name, url, params, expected_field):
    key = os.getenv(key_name, "").strip()
    if not key:
        return report(False, name, f"{key_name} is empty in .env")
    try:
        response = requests.get(url, params={**params, "api_key": key}, timeout=60)
    except requests.RequestException as error:
        # Print only the error type. The full message can contain the key.
        return report(False, name, f"no connection ({type(error).__name__})")
    if response.status_code != 200:
        return report(False, name, f"HTTP {response.status_code}, check the key")
    try:
        body = response.json()
    except ValueError:
        return report(False, name, "the answer was not JSON")
    if not isinstance(body, dict) or not body.get(expected_field):
        return report(False, name, f"answered, but '{expected_field}' is missing")
    return report(True, name, "key works")


def main():
    load_dotenv(ROOT / ".env")
    (ROOT / "data" / "raw").mkdir(parents=True, exist_ok=True)

    results = [check_package(name) for name in PACKAGES]
    results.append(
        check_api(
            "PVWatts",
            "PVWATTS_API_KEY",
            "https://developer.nlr.gov/api/pvwatts/v8.json",
            # Example values from the PVWatts docs, not this project's home.
            {
                "lat": 40,
                "lon": -105,
                "system_capacity": 4,
                "azimuth": 180,
                "tilt": 10,
                "array_type": 1,
                "module_type": 0,
                "losses": 14,
            },
            "outputs",
        )
    )
    results.append(
        check_api(
            "OpenEI",
            "OPENEI_API_KEY",
            "https://api.openei.org/utility_rates",
            {"version": 7, "format": "json", "limit": 1},
            "items",
        )
    )

    print("\nAll checks passed." if all(results) else "\nFix the FAIL lines, then run again.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
