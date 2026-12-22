# Findings

Each answer names the query behind it. The queries are in `sql/summaries.sql`.

Most of these results are for one modeled home, not a real household. Question 6 also uses 232 modeled homes. The sample home uses 10,124 kWh a year, about twice SDG&E's typical customer. Bills include the City of San Diego fee and leave out the California Climate Credit. They follow our reading of the tariff and have not been checked against a real bill.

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

**The average-bill shortcut gives every home about the same answer, even though their savings are very different.** Across 232 modeled San Diego homes with the same 5 kW system, the shortcut said $2,102 to $2,315 a year. The hour-by-hour model said $1,089 to $4,996. The shortcut was within 10% of the model for 25% of the homes. (Q6c)

![Scatter chart of 232 homes. The shortcut stays near $2,200 for every home while the model runs from about $1,100 to $5,000.](many_homes.svg)

The shortcut is too high for homes that use less power and too low for homes that use more. Each group has 58 homes, and the numbers are the middle home in each. (Q6d)

| Group | Yearly use | Solar used at home | Shortcut | Model | Shortcut is |
|---|---|---|---|---|---|
| Lowest use | 6,901 kWh | 36% | $2,221 | $1,658 | $572 too high |
| Second | 9,124 kWh | 46% | $2,232 | $2,098 | $147 too high |
| Third | 11,757 kWh | 55% | $2,249 | $2,600 | $368 too low |
| Highest use | 15,554 kWh | 68% | $2,257 | $3,320 | $1,049 too low |

The last column is the middle gap in the group, so it is not exactly the difference between the two columns before it.

**Why it happens.** The shortcut asks for the bill, but it only uses it to get an average price per kWh. That price is almost the same for all of these homes. It also assumes every home uses 40% of its solar. So how much power the home uses drops out of the math, and that is the main thing that sets the savings. (Q6f)

| Average home in the group | Yearly use | Solar used at home | Saved by solar | Saved by the rate switch | Total | Shortcut |
|---|---|---|---|---|---|---|
| Lowest-use quarter | 6,672 kWh | 36% | $1,481 | $143 | $1,624 | $2,216 |
| Highest-use quarter | 16,313 kWh | 69% | $2,269 | $1,126 | $3,394 | $2,258 |

A home that uses more keeps more of its solar instead of exporting it for about 3 cents. It also gains more from moving to the solar rate. The rate switch is the larger part of the difference.

### A better quick guess

One added input fixes most of the gap: yearly kWh, which is on the bill. (Q6g)

> Yearly savings = $359 + 19 cents for each kWh the home uses in a year

We fitted this line on half of the homes and tested it on the other 116, which it had not seen.

| Tested on 116 homes | Within 10% of the model | Middle miss |
|---|---|---|
| Average-bill shortcut | 27% | $464 |
| Yearly-use guess | 89% | $85 |

This line only fits these homes: modeled San Diego houses with a 5 kW system and 2026 prices. It is not a formula for other places, sizes or years. The hour-by-hour model is still needed to find the line, and to answer questions about batteries or using power at different times. Real homes may also differ from each other more than modeled ones do.

### Which number to show, and why

There were four ways to state this gap. We checked all four.

| Version | Result | Verdict |
|---|---|---|
| One home, solar savings only | 30% high | Depends on the home. Across 232 homes this runs from 15% low to 107% high |
| One home, total bill drop | 6% high | Depends on the home. Across 232 homes this runs from 55% low to 110% high |
| 232 homes, solar savings only | Middle home 21% high, 29% of homes within 10% | Sound, but leaves out the rate switch that comes with solar |
| **232 homes, total bill drop** | **Middle home 3% low, 25% of homes within 10%** | **The one we show** |

We show the last one for three reasons:

1. **It is the number a homeowner sees.** Going solar means moving to EV-TOU-5, so the bill drops by the total.
2. **It is fair to the shortcut.** By this measure the shortcut is not too high or too low for the middle home. The problem is that it cannot tell homes apart.
3. **It does not depend on which home we picked.** The other measure gives the same conclusion: about the same share of homes land within 10%.

We also tried it without the 71 homes that use less power in a year than the solar makes. The shortcut was within 10% for 31% of the 161 left. (Q6e)

**Limits.** These are modeled homes of one type: owner-occupied houses in the city of San Diego with gas heat and central air. All get the same 5 kW system. Homes that make more power than they use in a year may get a small extra payment that is left out. The shortcut uses one common set of guesses, and a careful user could enter better ones.

### One home in detail

For the sample home, **the average-bill shortcut says 5 kW of solar saves this home $2,254.79 a year. The hour-by-hour model says solar saves $1,728.08. The shortcut is $526.71 too high, or 30%.** (Q6a)

The shortcut values solar used at home at the home's average price (its yearly bill divided by its kWh). It guesses that 40% is used at home and that exports earn 8 cents.

Real calculators give very different answers for the same home and the same 5 kW system:

| Method | Yearly savings | Against solar only ($1,728.08) | Against solar and rate switch ($2,127.22) |
|---|---|---|---|
| Average bill | $2,254.79 | 30% high | 6% high |
| Calculator A | $1,715.82 | 1% low | 19% low |
| Calculator B | $1,587.13 | 8% low | 25% low |
| Calculator C | $3,774.80 | 118% high | 77% high |

**Why the average-bill shortcut differs.** Each step swaps one guess for the model's value. (Q6b)

| Step | Shortcut's guess | Model | Change |
|---|---|---|---|
| Share of solar used at home | 40% | 45% | +$183.18 |
| Price of the power solar replaces | $0.537 | $0.407 | -$498.37 |
| Export price | $0.080 | $0.035 | -$211.52 |
| **Solar savings** | | **$1,728.08** | |
| Rate switch, which the shortcut leaves out | | | +$399.14 |
| **Total change in the bill** | | **$2,127.22** | |

The biggest error is the price, for three reasons. The average price comes from the old rate, TOU-DR1, which costs more overall than the rate the home moves to. It includes the fixed daily charge, which solar does not reduce. And it includes the expensive 4 to 9 p.m. hours, while much of the solar replaces cheaper daytime power.

**A close answer is not a good method.** Calculator A lands within 1% on solar savings, but it uses a power price and an export price that are both wrong for this home. Its errors cancel out here. One home cannot show whether they would cancel for others.

Calculators A, B and C are public web calculators, run with their own SDG&E settings as read on 2026-12-22. All three use the model's solar production, so only the savings method differs. The links are in `data/rates/calculator_assumptions.csv`.

## 7. Sensitivity

**The export vintage matters more than a 5% rate increase.** (Q7)

| Case | Export credits | Solar saves | Total saves |
|---|---|---|---|
| Base: 2026 vintage, 2026 credits | $159.02 | $1,728.08 | $2,127.22 |
| 2026 vintage, 2027 credits | $153.47 | $1,722.19 | $2,121.33 |
| 2027 vintage, 2027 credits | $337.09 | $1,916.42 | $2,315.56 |
| Rates 5% higher | $159.02 | $1,806.22 | $2,225.19 |

- **Vintage:** in the same year, 2027, a 2027 system saves $194.23 more than a 2026 system. Its export credits are more than twice as high. The two vintages can only be compared in 2027, the first year both cover.
- **Rates 5% higher:** solar saves $78.14 more a year. Every price the home pays goes up 5%, and export credits stay the same.
- 2027 import rates were not published yet, so every case uses 2026 import rates.
