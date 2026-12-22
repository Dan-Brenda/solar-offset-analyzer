# Solar Offset Analyzer

Most solar calculators guess from your average bill. This one rebuilds the bill hour by hour and shows how far off that guess is.

**[Try the live app](https://solar-offset-analyzer.streamlit.app)** (if it is asleep, click the button to wake it up)

**New to solar or coding? Start with [the project in plain English](docs/explained.md).**

It is a Python and SQL model of what solar and a battery change on a home's electric bill under California's Net Billing Tariff (often called NEM 3.0). Version 1 covers one modeled sample home in San Diego, plus a 232-home comparison, on SDG&E rates: TOU-DR1 as the likely rate before solar and EV-TOU-5, the required rate with solar.

**Status:** the model and the web app are built. All seven questions are answered in [docs/findings.md](docs/findings.md). One month's no-solar bill matches a [hand calculation in Excel](docs/hand_check_july.xlsx) to the cent. Read the short version in the [case study](https://dan-brenda.github.io/solar-offset-analyzer.html).

## Main finding so far

**The average-bill shortcut gives every home about the same answer.** For 232 modeled San Diego homes with the same 5 kW solar system, it said $2,102 to $2,315 a year. The hour-by-hour model said $1,089 to $4,996. The shortcut was within 10% of the model for only 25% of the homes.

![Scatter chart of 232 homes. The shortcut stays near $2,200 for every home while the model runs from about $1,100 to $5,000.](docs/many_homes.svg)

**Why:** the shortcut uses the bill only to get an average price, so how much power the home uses drops out of the math. It is too high for homes that use less power and too low for homes that use more.

**A better quick guess:** adding one number from the bill, yearly kWh, put 89% of homes within 10% of the model, against 27% for the shortcut. That was tested on 116 homes the new guess had not seen. It fits these modeled homes only. [Details](docs/findings.md#a-better-quick-guess).

Savings here are the drop in the whole bill, including the required move to SDG&E's solar rate. [Why we show this number](docs/findings.md#which-number-to-show-and-why).

## The app

[Open it here](https://solar-offset-analyzer.streamlit.app). Pick a system size, add a battery, and see the bill change. It runs the same model as the findings, on the modeled sample home only.

![The app with a 5 kW system: yearly bill before, after, and the drop, with a chart of monthly bills.](docs/app.png)

![The app's average July day with a battery. The battery covers much of the home's use from 4 to 9 p.m.](docs/app_battery_day.png)

To run it from a copy of this repo, no API keys or downloads are needed:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py
```

## Sizes, batteries and timing

- **Sizing:** without a battery, savings per added kW fall from the start. The first kW saves $572 a year, the fifth adds $197.
- **Battery:** with 5 kW of solar, one common battery adds $503 to $1,872 a year across the 232 homes. The middle home gets $1,285. The cost of the battery is not included.
- **Timing:** solar made from 2 to 6 p.m. is 30% of the energy and 60% of the savings. In April, exported power earned an average of 0.3 cents per kWh.

Sizing and timing are for the one sample home.

![Bar chart of savings by hour. The bars jump at 2 p.m., peak at 4 p.m., and are low from 10 a.m. to 2 p.m.](docs/timing.svg)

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

## Rebuild everything (Windows PowerShell)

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
.\.venv\Scripts\python.exe scripts\build_sizing_battery.py
.\.venv\Scripts\python.exe scripts\download_homes.py
.\.venv\Scripts\python.exe scripts\build_many_homes.py
.\.venv\Scripts\python.exe scripts\build_app_data.py
.\.venv\Scripts\python.exe scripts\run_checks.py
.\.venv\Scripts\python.exe -m pytest
```

## Privacy

The repo and the public app use a modeled sample home only. Real meter data is never committed.

## Later

- PG&E on E-ELEC and SCE on TOU-D-PRIME
- A user's own Green Button file, run locally
- A smarter battery rule
- The year-end surplus adjustment for systems that make more than the home uses

## Data credit

Data includes information from the ResStock™ dataset developed by the National Renewable Energy Laboratory (NREL) with funding from the U.S. Department of Energy (DOE). ResStock 2025 Release 1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [doi.org/10.25984/1876417](https://doi.org/10.25984/1876417). Hours were added up and moved from 2018 to 2026.

## Not advice

This tool estimates bill effects from public rates. It does not recommend buying solar, a battery or any product.
