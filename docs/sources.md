# Sources

One row per input. Fill in the version and download date when the file is downloaded. No number is used before its row is complete.

| Input | Source | Version or effective date | Downloaded | Raw file |
|---|---|---|---|---|
| Household load (sample) | [NREL ResStock](https://resstock.nrel.gov/datasets), home 98825 | 2025 Release 1, 2018 weather, baseline (upgrade 0) | 2026-12-22 | `resstock/98825-0.parquet` |
| List of California homes, used to choose the sample | Same release | 2025 Release 1, baseline | 2026-12-22 | `resstock/CA_upgrade0.parquet` |
| Hourly use for 232 matching homes | Same release | 2025 Release 1, baseline. Two columns per home | 2026-12-22 | `resstock/homes/` |
| Typical SDG&E use, 400 kWh a month | [SDG&E rate change alert](https://www.sdge.com/sites/default/files/August%202026%20Electric%20Rate%20Change%20Alert.pdf) | August 2026 | web page | none |
| Hourly solar production | [PVWatts V8 API](https://developer.nlr.gov/docs/solar/pvwatts/v8/) | Version 8.5.0, weather NSRDB PSM V3 GOES tmy-2020 3.2.0, station 72872 | 2026-12-22 | `pvwatts/miramar_5kw_south_tilt20.json` |
| Hourly export credits, vintage 2026 | [SDG&E Solar Billing Plan export pricing](https://www.sdge.com/solar/solar-billing-plan/export-pricing), "Legacy 2026 Export Pricing" | NBT26, CSV dated 2025-08-01 | 2026-12-22 | `sdge_exports/sdge_export_vintage_2026.zip` |
| Hourly export credits, vintage 2027 | Same page, "Legacy 2027 Export Pricing" | NBT27, CSV dated 2026-10-26 | 2026-12-22 | `sdge_exports/sdge_export_vintage_2027.zip` |
| TOU-DR1 prices | [SDG&E total electric rates](https://www.sdge.com/total-electric-rates), "Schedule TOU-DR1 Total Rates Table" | Four sheets, effective 1/1, 4/1, 6/1 and 8/1/2026 | 2026-12-22 | `sdge_rates/` |
| EV-TOU-5 prices | [SDG&E total electric rates](https://www.sdge.com/total-electric-rates), "Schedule EV-TOU-5 Total Rates Table" | Four sheets, effective 1/1, 4/1, 6/1 and 8/1/2026 | 2026-12-22 | `sdge_rates/` |
| Time-of-use hours now in effect | [SDG&E EV plans page](https://www.sdge.com/residential/pricing-plans/about-our-pricing-plans/electric-vehicle-plans) and [TOU-DR1 page](https://www.sdge.com/whenmatters) | Read 2026-12-22 | web page | none |
| Time-of-use hours before May 1, 2026 | [Schedule TOU-DR1](https://www.sdge.com/sites/default/files/elec_elec-scheds_tou-dr1.pdf), Sheet 4 | Posted copy is from 2018, used for hours only | web page | none |
| Midday window change on May 1, 2026 | [SDG&E announcement](https://sdgetoday.com/NewSuperPeakHours) | Read 2026-12-22 | web page | none |
| Holidays | [SDG&E Electric Rule 1](https://www.sdge.com/sites/default/files/elec_elec-rules_erule1.pdf) | Read 2026-12-22 | web page | none |
| Seasons | [Schedule EECC](https://www.sdge.com/sites/default/files/elec_elec-scheds_eecc.pdf) | Posted copy is from 2018, used for season dates only | web page | none |
| Baseline allowance, franchise fee, time-of-use hours and seasons now in effect | [Schedule TOU-DR1](https://tariffsprd.sdge.com/view/tariff/?utilId=SDGE&bookId=ELEC&tarfKey=898), Sheets 2, 6 and 9 | Effective September 30, 2026, Advice Letter 4874-E. Prices match the August 1 sheet | read 2026-12-22 | none |
| EV-TOU-5 franchise fee, and no baseline credit | [Schedule EV-TOU-5](https://tariffsprd.sdge.com/view/tariff/?utilId=SDGE&bookId=ELEC&tarfKey=930), Sheets 2 to 7 | Effective September 30, 2026, Advice Letter 4874-E. Prices match the August 1 sheet | read 2026-12-22 | none |
| Net billing rules: export credits, non-bypassable charges, rollover, size limit, year-end surplus | [Schedule NBT](https://tariffsprd.sdge.com/view/tariff/?utilId=SDGE&bookId=ELEC&tarfKey=1064), Sheets 3 to 17 | Sheets effective November 30, 2023 to July 1, 2024 | read 2026-12-22 | none |
| Example battery: size, power and efficiency | [Tesla Powerwall 3 data sheet](https://digitalassets.tesla.com/tesla-contents/image/upload/powerwall-3-datasheet-na-en.pdf) | North America, read 2026-12-22 | web page | none |
| Public solar calculators A, B and C | Links in `data/rates/calculator_assumptions.csv` | Formulas and SDG&E settings from each page | read 2026-12-22 | none |
| Miramar on the Coastal and Inland line | [SDG&E weather workpaper](https://www.sdge.com/sites/default/files/regulatory/Chapter_2_WP_Weather_Design_2027_CAP_FINAL.pdf) | 2027 gas cost filing | read 2026-12-22 | none |
| Required rate for solar customers | [CPUC net billing page](https://www.cpuc.ca.gov/nem) | Lists EV-TOU-5 for SDG&E. Read 2026-12-22 | web page | none |

Raw files are in `data/raw/`, which is not committed. The exact links and SHA-256 fingerprints are in `scripts/download_exports.py`, `scripts/download_rates.py`, `scripts/download_load.py` and `scripts/download_solar.py`. The plan's OpenEI rate database was not needed, because the prices come straight from SDG&E's sheets.
