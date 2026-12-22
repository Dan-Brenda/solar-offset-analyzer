"""Save the small sample files that the public app reads.

Run from the repo folder, after all the other build scripts:
    .\\.venv\\Scripts\\python.exe scripts\\build_app_data.py

Only modeled homes and public rates go in these files. Real meter data never does.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
SAMPLE = ROOT / "data" / "sample"
KEYS = ["timestamp_utc", "timestamp_local"]


def read(name):
    return pd.read_parquet(PROCESSED / f"{name}.parquet")


def main():
    solar = read("solar_hourly")
    solar = solar[solar["system_kw"] == 5].rename(columns={"kwh_produced": "kwh_produced_5kw"})
    credits = read("export_credit_hourly")
    credits = credits[
        (credits["vintage"] == 2026) & (credits["timestamp_local"].dt.year == 2026)
    ]
    hours = (
        read("load_hourly")[KEYS + ["kwh_used"]]
        .merge(solar[KEYS + ["kwh_produced_5kw"]], on=KEYS, validate="one_to_one")
        .merge(credits.drop(columns="vintage"), on=KEYS, validate="one_to_one")
    )
    if len(hours) != 8760:
        raise ValueError(f"expected 8,760 hours, found {len(hours)}")

    hours.to_parquet(SAMPLE / "app_hours.parquet", index=False)
    read("import_price_hourly").to_parquet(SAMPLE / "app_prices.parquet", index=False)

    homes = read("many_homes")[["kwh_used", "shortcut", "model_total", "battery_adds"]]
    homes.round(2).to_csv(SAMPLE / "app_homes.csv", index=False)
    sizes = read("sizing")
    sizes = sizes[sizes["allowed"]]
    sizes[["size_kw", "battery", "saves", "last_kw_saves"]].to_csv(
        SAMPLE / "app_sizes.csv", index=False
    )
    for path in sorted(SAMPLE.glob("app_*")):
        print(f"{path.name:22} {path.stat().st_size / 1024:6.0f} KB")


if __name__ == "__main__":
    main()
