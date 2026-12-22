# Findings

Each answer names the query behind it. The queries are in `sql/summaries.sql`.

Most of these results are for one modeled home, not a real household. Questions 4 and 6 also use 232 modeled homes. The sample home uses 10,124 kWh a year, about twice SDG&E's typical customer. Bills include the City of San Diego fee and leave out the California Climate Credit. They follow our reading of the tariff and have not been checked against a real bill.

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

**Without a battery, the savings per added kW fall right from the start.** The first kW saves $572 a year. The fifth adds $197 and the eighth adds $140. (Q3a)

![Line chart of savings per added kW. Solar only falls from the first kW. Solar with a battery rises to 3 kW, then falls.](sizing.svg)

| System size | Solar only saves | Last kW added | With a battery saves | Last kW added |
|---|---|---|---|---|
| 1 kW | $572.42 | $572.42 | $591.57 | $591.57 |
| 2 kW | $990.12 | $417.70 | $1,402.02 | $810.45 |
| 3 kW | $1,291.44 | $301.32 | $2,232.11 | $830.09 |
| 4 kW | $1,531.53 | $240.09 | $2,845.13 | $613.02 |
| 5 kW | $1,728.08 | $196.55 | $3,255.36 | $410.23 |
| 6 kW | $1,901.13 | $173.05 | $3,493.80 | $238.44 |
| 7 kW | $2,054.74 | $153.61 | $3,640.53 | $146.73 |
| 8 kW | $2,194.47 | $139.73 | $3,744.88 | $104.35 |
| 9 kW, over the limit | $2,319.59 | $125.12 | $3,834.56 | $89.68 |
| 10 kW, over the limit | $2,430.77 | $111.18 | $3,901.01 | $66.45 |

Savings are against the no-solar bill on EV-TOU-5. The rate switch saves another $399.14 at any size.

**Why it falls.** The first panels run things the home is already using, so 98% of the first kW is used at home. For the fifth kW it is 14%. The rest is exported for a few cents. (Q3b)

**With a battery, the drop starts later.** The second and third kW each save more than $800, because the battery stores the extra. After that the battery fills up more often, and the savings per kW fall quickly.

**Two limits on the larger sizes:**

- **SDG&E's size limit.** A system may be sized to make up to 100% of the home's yearly use, about 5.9 kW here. It can go up to 150%, about 8.9 kW, if the owner signs a form saying use will grow. So 9 and 10 kW are shown only to complete the curve.
- **Year-end surplus.** From 6 kW without a battery, or 7 kW with one, the home sends out more than it buys. SDG&E then takes back the credits on the surplus at its own average rate and pays a different rate. The model leaves this out because SDG&E's average is not in our sources. To show the scale: at this home's own average credit, the amount taken back would be about $6 at 6 kW and $131 at 8 kW, before the replacement payment. (Q3c)

## 4. Battery

**For the sample home with 5 kW of solar, a battery cuts the bill by another $1,527.28 a year, from $3,309.76 to $1,782.48.** (Q3a) **Most homes get less.** Across the 232 modeled homes, the same battery adds $503 to $1,872, and the middle home gets $1,285. The sample home gets more than 85% of them. (Q4d)

![Bar chart of monthly bills. The battery lowers every month, most of all from June to October.](battery.svg)

- **What it does:** it takes in 2,656 kWh of extra solar and gives back 2,357 kWh. The other 11% is lost. (Q4a)
- **Evenings:** power bought from 4 to 9 p.m. drops from 2,722 kWh to 365 kWh. (Q4a)
- **Best months:** it saves $153 to $204 a month from June to October, and $71 to $106 a month the rest of the year. (Q4b)
- **How full it gets:** it fills up on 238 of 365 days. (Q4c)
- **It needs enough solar.** With 1 kW of solar there is almost nothing extra to store, so it adds $19 a year. It adds the most at 6 kW, $1,593. (Q3a)

**The rule.** Charge only from extra solar. Discharge only from 4 to 9 p.m., and only to cover what the home needs. Never charge from the grid or send battery power to it. The battery holds 13.5 kWh, like one common home battery.

**Limits.** These are bill savings only. The cost of a battery is not included, so this does not show whether one pays for itself. The model knows each hour's use exactly, and it leaves out battery wear, the power the battery uses while idle, and any energy held back for outages. Real savings would likely be lower.

## 5. Timing

These numbers are for the 5 kW system with no battery, and they include the city fee.

**Solar made from 2 to 6 p.m. is 30% of the energy and 60% of the savings.** (Q5a)

![Bar chart of savings by hour. The bars jump at 2 p.m., peak at 4 p.m., and are low from 10 a.m. to 2 p.m.](timing.svg)

| Time of day | Share of the solar | Used at home | Exports | Share of the savings |
|---|---|---|---|---|
| Before 10 a.m. | 17% | $264.42 | $33.95 | 17% |
| 10 a.m. to 2 p.m. | 52% | $239.32 | $108.64 | 20% |
| 2 to 6 p.m. | 30% | $1,006.31 | $25.61 | 60% |
| After 6 p.m. | 1% | $49.89 | $0.00 | 3% |

Midday solar is worth less for two reasons. More of it is exported, and the power it replaces is at the lowest price, because 10 a.m. to 2 p.m. is now super off-peak on weekdays too.

**June to October brings 61% of the savings.** July and August are the biggest months, at 15% each. (Q5b)

**Spring exports are worth almost nothing.** In April, an exported kWh earned an average of 0.3 cents. (Q5b)

| Exports that earned | kWh | Share of exports | Total earned |
|---|---|---|---|
| Under 1 cent | 1,035 | 22% | $4.39 |
| 1 to 5 cents | 1,945 | 41% | $51.37 |
| 5 cents or more | 1,766 | 37% | $103.25 |

All of the exports that earned under 1 cent were in March to June. Totals are before the city fee. (Q5c)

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

**Limits.** These are modeled homes of one type: owner-occupied houses in the city of San Diego with gas heat and central air. All get the same 5 kW system. Homes that send out more power than they buy in a year would have some credits taken back and replaced at a different rate. The model leaves that out. The shortcut uses one common set of guesses, and a careful user could enter better ones.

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
