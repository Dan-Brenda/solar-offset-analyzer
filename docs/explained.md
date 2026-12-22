# The project in plain English

*No background in solar, energy or coding needed.*

**Want to click around first?** [Open the app](https://solar-offset-analyzer.streamlit.app). If it is asleep, click the button to wake it up.

## What it is

Solar panels cost a lot, so people want to know one thing first: **how much will they lower my electric bill?**

Many free online calculators answer with a quick guess. This project works out the answer the long way, one hour at a time for a whole year. Then it compares the two.

**What it found:** the quick guess gives almost every home the same answer, because it leaves out how much power the home uses. Adding that one number fixes most of the problem.

## Why the answer is hard to get right

Three things surprise most people.

**1. The price of electricity changes during the day.** In San Diego, power bought from 4 to 9 p.m. can cost several times more than power bought at noon. It works like surge pricing for a ride.

**2. Solar panels make most of their power at midday.** That is often when nobody is home. When the panels make more than the house needs, the extra goes out to the power company's wires.

**3. The power company pays very little for that extra power.** Under California's current rules, the home in this project earns about 3 cents for each unit it sends out. It pays 12 to 80 cents for each unit it buys.

So what matters is how much of its own solar power a home can use. Power used at home replaces power it would have bought. Power sent out earns very little.

## The problem with the quick guess

A typical quick guess asks for your bill, works out your average price, and assumes every home uses the same share of its own solar power, such as 40%.

It is like guessing a family's grocery bill from the average price of an item, without asking how many people they feed.

## What it found

The project tested 232 San Diego homes. Each one got the same size solar system.

| | Yearly savings, lowest home to highest home |
|---|---|
| The quick guess | $2,102 to $2,315 |
| The hour-by-hour method | $1,089 to $4,996 |

![Chart of 232 homes. The quick guess forms a flat line near $2,200, while the hour-by-hour answers run from about $1,100 to $5,000.](many_homes.svg)

Each dot is one home. If the quick guess worked, the dots would climb along the diagonal line. Instead they sit in a flat row.

- Homes that use **less** electricity were usually promised **too much**.
- Homes that use **more** were usually promised **too little**.
- The quick guess came within 10% of the detailed answer for only 1 home in 4.

## Why the two answers differ

The quick guess leaves out the most important thing: **how much electricity the home uses.** It asks for the bill, but only to get an average price, and that price is about the same for all of these homes.

How much a home uses matters for two reasons:

1. **Busier homes use more of their own solar power.** The homes that use the least kept about a third of it. The homes that use the most kept about two thirds.
2. **Going solar moves a home to a different price list.** In this test, homes that use more gained more from that change.

## Why not just use the detailed answer?

You should, when you can. That is what this project does. But the detailed way needs a full year of hourly records and thousands of prices, and most people do not have those handy. Quick guesses exist because they only need a bill.

So the project went one step further and asked: **can a quick guess be both easy and good?** Yes, for these homes. Adding one number that is already on the bill, yearly electricity use, made a big difference:

| Tested on 116 homes the new guess had never seen | Within 10% of the detailed answer | Typical miss |
|---|---|---|
| The usual quick guess | 27% of homes | $464 a year |
| A quick guess that includes yearly use | 89% of homes | $85 a year |

The detailed method is what made the better guess possible. It is also needed for harder questions, such as what a battery would add.

**Why that matters:** someone could spend thousands of dollars based on a number that would have looked about the same for any house on the street.

## What about more panels, or a battery?

The project also tried different system sizes, and added a home battery. A battery saves extra solar from the middle of the day and uses it in the evening, when power costs the most.

- **More panels help less and less.** In the sample home, the first kW of panels saves $572 a year. The fifth adds only $197. The home can use nearly all of the first panels' power, but most of the later power is sent out for a few cents.
- **A battery changes that.** With 5 kW of panels, the same battery saved the 232 homes another $503 to $1,872 a year. The middle home saved $1,285. This does not count what the battery costs.
- **Time of day matters.** Solar made from 2 to 6 p.m. was 30% of the energy but 60% of the savings.

![Chart of savings by hour of the day. The bars are low from 10 a.m. to 2 p.m. and highest at 4 p.m.](timing.svg)

## How it works

Picture a very patient bookkeeper who goes through all 8,760 hours of a year and asks the same questions each time:

1. How much electricity did the home use this hour?
2. How much did the solar panels make?
3. Did the home need to buy power, or did it have extra to send out?
4. What did power cost at that hour, and what was the extra worth?

At the end of each month, the bookkeeper adds it all up into a bill. It does this for the home without solar and again with solar. The difference is the savings.

A computer does this in seconds. The instructions are written in two common languages: **Python**, which does the step-by-step work, and **SQL**, which asks questions of large tables and double-checks the answers.

### Where the information comes from

Everything is free and public.

| Information | Where it comes from |
|---|---|
| How much power homes use each hour | Computer-modeled homes from a U.S. national energy lab |
| How much power panels make each hour | A solar calculator from the same lab, based on San Diego weather |
| What electricity costs | San Diego Gas & Electric's published prices |
| What extra solar power is worth | San Diego Gas & Electric's published price files |

No real person's electricity records are used.

### How we know the math is right

- One month's bill was also worked out in Excel. It matched to the penny.
- Every hour has to balance. Power cannot appear or disappear.
- The bills for all 232 homes were worked out a second way, and the two agreed.
- Dozens of automatic tests run whenever something changes.

## What each phase does

The project is built in steps, like a house.

| Phase | What it handles | Status |
|---|---|---|
| 0. Setup | Gets the workspace and tools ready | Built |
| 1. Gather the information | Collects a year of home use, sunshine and prices, and lines them up hour by hour | Built |
| 2. The bill before solar | Works out what the home pays with no panels, and checks one month in Excel | Built |
| 3. The bill after solar | Adds the panels and works out the new bill | Built |
| 4. Test the quick guess | Compares the quick guess with the detailed answer for 232 homes, finds out why they differ, and tests a better quick guess | Built |
| 5. Panel sizes and batteries | Shows how much each added kW of panels saves, what a home battery adds, and which hours matter most | Built |
| 6. A web page anyone can use | Turns the project into a simple page people can click through | Built |

## Why it was built

Daniel Brenda worked at a solar company, JKB Energy, from 2019 to 2021. California later changed its rules so that extra solar power earns much less. He built this project to learn the new rules by working through them, and to show how he solves a real energy problem with data.

## What it does not do

- **It does not describe your home.** The homes are realistic computer models, not real households.
- **It has not been checked against a real electric bill.** It follows the power company's published rules as we read them.
- **It covers one area,** San Diego, and one type of house.
- **It is not advice.** It does not tell anyone to buy solar panels, a battery or anything else.

## A few words you may see

| Word | What it means |
|---|---|
| kWh (kilowatt-hour) | The unit electricity is sold in, like a gallon of gas. Running a microwave for an hour uses about one. |
| kW (kilowatt) | The size of a solar system. This project uses 5 kW, a small to medium home system. |
| Export | Extra solar power sent out to the power company's wires. |
| Rate | The power company's price list. A home with new solar has to use a specific one. |
| Net billing, or NEM 3.0 | California's current rules for what homes with solar pay and earn. |
| Model | A careful calculation that stands in for the real thing. |

## Want more detail?

- [Findings](findings.md): every answer, with the numbers behind it
- [Decisions](decisions.md): every choice made along the way, and why
- [Sources](sources.md): where each number came from
