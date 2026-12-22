# Solar Offset Analyzer

Most solar calculators guess from your average bill. This one rebuilds the bill from hourly meter data, so the savings estimate reconciles.

It is a Python and SQL model of what solar and a battery change on a home's electric bill under California's Net Billing Tariff (often called NEM 3.0). Version 1 covers one sample San Diego home on SDG&E's EV-TOU-5 rate.

**Status:** Phase 0, setup. No results yet.

## The seven questions

1. **Baseline:** What is the home's yearly bill on EV-TOU-5 with no solar, by month and by time-of-use period?
2. **Solar only:** With a given system size, how much solar is used in the home, how much is exported, what are the export credits worth, and what is the new bill?
3. **Sizing:** Across system sizes, where do the savings per added kW start to fall off?
4. **Battery:** With a simple rule (charge from extra solar, discharge from 4 to 9 p.m.), how much more does a battery save?
5. **Timing:** Which hours and months create most of the savings, and which exports are worth almost nothing?
6. **Method gap:** How far off is the average-bill shortcut most free calculators use, compared with the interval model?
7. **Sensitivity:** How much do the answers move with a different export-rate vintage or a 5% rate increase?

Answers will go in [docs/findings.md](docs/findings.md), each tied to a query.

## How accuracy is handled

- Every number traces to a source file, a query or a test. Sources are logged in [docs/sources.md](docs/sources.md).
- One month's bill is calculated by hand in Excel and must match the code to the cent.
- Energy must balance every hour.
- Every modeling choice and its reason is in [docs/decisions.md](docs/decisions.md).

## Run it (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# paste your two free API keys into .env, then:
.\.venv\Scripts\python.exe scripts\check_setup.py
.\.venv\Scripts\python.exe -m pytest
```

## Privacy

The repo and the public app use a modeled sample home only. Real meter data is never committed.

## Later

- PG&E on E-ELEC and SCE on TOU-D-PRIME
- A user's own Green Button file, run locally
- A smarter battery rule

## Not advice

This tool estimates bill effects from public rates. It does not recommend buying solar, a battery or any product.
