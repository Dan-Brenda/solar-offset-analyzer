# Findings

Each answer names the query behind it. The queries are in `sql/summaries.sql`.

These results are for one modeled home, not a real household. It uses 10,124 kWh a year, about twice SDG&E's typical customer. Bills include the City of San Diego fee and leave out the California Climate Credit. They follow our reading of the tariff and have not been checked against a real bill.

## 1. Baseline

**With no solar, the home pays $5,436.98 a year on TOU-DR1 and $5,037.84 on EV-TOU-5.** (Q1a)

- The highest month on both rates is July: $784.43 on TOU-DR1 and $776.91 on EV-TOU-5. (Q1b)
- EV-TOU-5 costs less for the year, but more in June, September and October. (Q1b)
- Power used from 4 to 9 p.m. is 34% of the kWh. It is 43% of energy charges on TOU-DR1 and 53% on EV-TOU-5. (Q1c)

## 2. Solar only

**A 5 kW system makes 8,579 kWh a year and brings the bill to $3,309.76.** (Q2a, Q2c)

- **Used at home:** 3,832 kWh, 45% of the solar. **Exported:** 4,747 kWh. The home still buys 6,291 kWh. (Q2a)
- **Export credits:** $159.02 for the year, an average of 3.35 cents per kWh. All of it was used in the month it was earned, so nothing rolled over. (Q2b)

| Step | Yearly bill | Saves |
|---|---|---|
| TOU-DR1, no solar | $5,436.98 | |
| Switch to EV-TOU-5 | $5,037.84 | $399.14 |
| Add 5 kW of solar | $3,309.76 | $1,728.08 |

Of the $1,728.08 from solar, $1,559.87 comes from power the home did not have to buy. Only $168.21 comes from exports. (Q2c) So 55% of the solar earned about 10% of the solar savings.

## 3. Sizing

Not answered yet.

## 4. Battery

Not answered yet.

## 5. Timing

Not answered yet.

## 6. Method gap

Not answered yet.

## 7. Sensitivity

Not answered yet.
