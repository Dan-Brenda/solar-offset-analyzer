# Solar Offset Analyzer

Most solar calculators guess from your average bill. This one rebuilds the bill hour by hour and shows how far off that guess is.

It is a Python and SQL model of what solar and a battery change on a home's electric bill under California's Net Billing Tariff (often called NEM 3.0). Version 1 covers one modeled sample home in San Diego on SDG&E rates: TOU-DR1 as the likely rate before solar and EV-TOU-5, the required rate with solar.

**Status:** Phase 4, method gap and sensitivity, is built. Questions 1, 2, 6 and 7 are answered in [docs/findings.md](docs/findings.md). One month's no-solar bill matches a [hand calculation in Excel](docs/hand_check_july.xlsx) to the cent. System sizes and batteries come next.

## Main finding so far

For one modeled San Diego home, the average-bill shortcut overstates what 5 kW of solar saves by 30%: $2,255 a year against $1,728 from the hour-by-hour model. The biggest reason is price. The shortcut values solar at the home's old average price, which includes the fixed charge and expensive evening hours that solar mostly does not replace. Three public calculators gave answers from $1,587 to $3,775 for the same home.

## The seven questions

1. **Baseline:** What is the home's yearly bill with no solar, by month and by time-of-use period, on its likely rate before solar (TOU-DR1) and on EV-TOU-5?
2. **Solar only:** With a given system size, how much solar is used in the home, how much is exported, what are the export credits worth, and what is the new bill? How much of the change comes from the rate switch, and how much from solar?
3. **Sizing:** Across system sizes, where do the savings per added kW start to fall off?
4. **Battery:** With a simple rule (charge from extra solar, discharge from 4 to 9 p.m.), how much more does a battery save?
5. **Timing:** Which hours and months create most of the savings, and which exports are worth almost nothing?
6. **Method gap:** How far off is the average-bill shortcut most free calculators use, compared with the interval model?
7. **Sensitivity:** How much do the answers move with the 2027 export-rate vintage instead of 2026, or with a 5% rate increase?

Answers are in [docs/findings.md](docs/findings.md), each tied to a query.

## How accuracy is handled

- Every number traces to a source file, a query or a test. Sources are logged in [docs/sources.md](docs/sources.md).
- One month's bill is calculated by hand in Excel and must match the code to the cent. This shows the code follows our reading of the tariff. It does not show a match to a real bill.
- Energy must balance every hour.
- Every modeling choice and its reason is in [docs/decisions.md](docs/decisions.md).

## Run it (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# paste your two free API keys into .env, then:
.\.venv\Scripts\python.exe scripts\check_setup.py
.\.venv\Scripts\python.exe scripts\download_exports.py
.\.venv\Scripts\python.exe scripts\download_rates.py
.\.venv\Scripts\python.exe scripts\download_load.py
.\.venv\Scripts\python.exe scripts\download_solar.py
.\.venv\Scripts\python.exe scripts\build_baseline.py
.\.venv\Scripts\python.exe scripts\build_solar.py
.\.venv\Scripts\python.exe scripts\build_comparison.py
.\.venv\Scripts\python.exe scripts\run_checks.py
.\.venv\Scripts\python.exe -m pytest
```

## Privacy

The repo and the public app use a modeled sample home only. Real meter data is never committed.

## Later

- PG&E on E-ELEC and SCE on TOU-D-PRIME
- A user's own Green Button file, run locally
- A smarter battery rule
- Run the shortcut comparison on many homes, to see whether its errors cancel or grow

## Data credit

Data includes information from the ResStock™ dataset developed by the National Renewable Energy Laboratory (NREL) with funding from the U.S. Department of Energy (DOE). ResStock 2025 Release 1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [doi.org/10.25984/1876417](https://doi.org/10.25984/1876417). Hours were added up and moved from 2018 to 2026.

## Not advice

This tool estimates bill effects from public rates. It does not recommend buying solar, a battery or any product.
