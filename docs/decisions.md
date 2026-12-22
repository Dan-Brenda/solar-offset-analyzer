# Decisions

Every modeling choice and its reason.

## Made

| Date | Decision | Reason |
|---|---|---|
| 2026-12-21 | `data/raw/`, `data/processed/` and `data/personal/` are not committed | Real meter data must never reach the repo. Processed tables could carry it too, and scripts can rebuild them. |
| 2026-12-21 | API keys live in `.env`, which is not committed | The repo is public. |
| 2026-12-21 | Package versions are pinned in `requirements.txt` | Anyone who rebuilds this gets the same results. |
| 2026-12-22 | Main export-credit vintage is 2026. Vintage 2027 is kept for the Phase 4 comparison | SDG&E publishes a separate file for each. They can only be compared in a year both cover, and the first is 2027. |
| 2026-12-22 | Every hourly table keeps UTC time and San Diego time, and tables join on UTC | San Diego clocks skip an hour in March and repeat one in November. UTC does neither. |
| 2026-12-22 | Generation and delivery credits stay in separate columns | The two kinds of credit are tracked separately on the bill. |
| 2026-12-22 | The home buys its generation from SDG&E, not from a community choice provider | SDG&E's posted generation credits do not apply to community choice customers. This is a limit of version 1. |
| 2026-12-22 | The download script stops if a source file's SHA-256 fingerprint changes | SDG&E can replace a file at the same link. Rates must not change without a review. |
| 2026-12-22 | The model year is 2026 | SDG&E has published rate sheets for all of it. |
| 2026-12-22 | TOU-DR1 is the rate before solar | SDG&E's rate sheet says a typical household is most likely on it. |
| 2026-12-22 | Each day uses the rate sheet in effect that day: January 1, April 1, June 1 and August 1, 2026 | Prices changed on each of those dates. SDG&E lists the August 1 sheet as current. |
| 2026-12-22 | Weekday 10 a.m. to 2 p.m. is super off-peak in March and April, and on every weekday from May 1, 2026 | SDG&E made the window year-round on May 1, 2026. |
| 2026-12-22 | Holidays follow SDG&E Electric Rule 1. A Sunday holiday also covers Monday. A Saturday holiday does not move | This list matches the holiday codes in SDG&E's export files for every year from 2026 to 2045. |
| 2026-12-22 | Non-bypassable charges are public purpose, nuclear decommissioning, competition transition, and wildfire fund with DWR bond | SDG&E's Schedule NBT, Sheets 4 and 5, lists these charges. |
| 2026-12-22 | The sample home is ResStock home 98825 | It is closest to the median yearly use of 232 owner-occupied houses in the city of San Diego with gas heat, central air, and no pool, solar or electric car. `scripts/choose_home.py` repeats the choice. |
| 2026-12-22 | The home uses 10,124 kWh a year, about 844 a month. This is a limit of version 1 | SDG&E's typical customer, which covers all home types, uses 400 kWh a month. Results are for a larger home, not an average customer. |
| 2026-12-22 | ResStock's 2018 hours move to 2026 by whole days, so January 4, 2018 becomes January 1, 2026 | Both are Thursdays, so weekdays stay weekdays. Both daylight saving dates line up too. January 1 to 3, 2018 go to the end of the year. |
| 2026-12-22 | ResStock times are read as Eastern Standard Time, marking the end of each 15 minutes | ResStock's README says so. |
| 2026-12-22 | The home's habits already follow daylight saving time | ResStock's guide says both yes and no. In 60 San Diego homes, use moved one hour earlier in standard time right after the March change, so the answer is yes. |
| 2026-12-22 | The load uses 2018 weather with 2026 prices | It is the weather year ResStock used. A hot spell in the load will not match the same day in the solar data. |
| 2026-12-22 | The solar system is 5 kW on a fixed roof mount, facing south at a 20 degree tilt, with standard panels | A simple, common setup. The sample home faces south in ResStock. Phase 5 tries other sizes. |
| 2026-12-22 | System losses are 14% | This is the usual PVWatts value. It covers wiring, dirt, small mismatches and downtime. There is no extra shading, and no yearly wear, because the model covers one year. |
| 2026-12-22 | Solar uses the Miramar location | ResStock used the Miramar weather station for the sample home, so both are in the same area. |
| 2026-12-22 | PVWatts' first hour is midnight to 1 a.m. on January 1, Pacific Standard Time | On 190 clear days, the middle of the sunlight lands within about 10 minutes of true solar noon. Any other reading would be off by about an hour. |
| 2026-12-22 | Solar days keep their calendar date and use a typical weather year | The sun's path depends on the date. The typical year is not 2018 or 2026, so cloudy days do not line up with the home's use. This is a limit of version 1. |
| 2026-12-22 | Bills run by calendar month | Real billing cycles start on different days for each customer. Calendar months also line up with SDG&E's 2026 price changes, which all fall on the first of a month. |
| 2026-12-22 | Each bill line is rounded to the cent, then added up. kWh are not rounded | Bills show each line in dollars and cents. SDG&E's exact rounding steps are not published in the schedule. |
| 2026-12-22 | The home gets the Coastal, gas heat baseline allowance: 9.0 kWh a day in summer and 9.2 in winter | ResStock puts the home in state climate zone 7, the coastal zone. SDG&E describes its Miramar weather station as on the line between Coastal and Inland. Using Inland would lower the yearly TOU-DR1 bill by about $44. |
| 2026-12-22 | The 5.78% City of San Diego franchise fee is added to the whole bill | Both schedules apply it to the monthly billings of customers inside the city, and the sample home is in the city. A home outside the city would not pay it. |
| 2026-12-22 | The Base Services Charge is the only fixed charge | SDG&E's current schedules list no other daily charge or minimum bill for this kind of customer. |
| 2026-12-22 | The California Climate Credit ($49.36, twice a year) is left out | Homes can get it on either rate, so it does not change any comparison. Real bills would be lower by that amount. |
| 2026-12-22 | Small state and local taxes are left out | They are not in SDG&E's rate schedules. |
| 2026-12-22 | Home use and solar are matched by the hour | SDG&E's meter records every 15 minutes, but PVWatts is hourly. Spreading each hour of solar evenly over 15-minute home use changes solar used at home by only 7 kWh a year (3,825 against 3,832). |
| 2026-12-22 | Generation credits pay only generation charges, and delivery credits pay only delivery charges. Neither pays non-bypassable charges or the Base Services Charge | Schedule NBT, Special Condition 3c. |
| 2026-12-22 | Unused credits carry to the next month. The year starts on January 1 with none | Schedule NBT, Special Conditions 3d and 3f. A real home's year starts when its system is approved. For 5 kW it makes no difference, because no credits are left over. |
| 2026-12-22 | The city franchise fee is figured after export credits | The schedule applies it to the monthly billing. The order is our reading. If the fee came before credits, the solar bill would be $9.19 a year higher. |
| 2026-12-22 | No payment for yearly extra power | The sample home uses more than the 5 kW system makes, so there is none. Larger sizes are covered below. |
| 2026-12-22 | The average-bill shortcut uses the home's own average price on TOU-DR1, 40% used at home, and 8 cents for exports | The average price is what a calculator gets from a bill. The other two numbers are calculator A's settings for SDG&E. |
| 2026-12-22 | Three public calculators are compared, using the formulas and SDG&E settings on their own pages | This keeps the shortcut real instead of made up. They were found by searching, so they are examples, not a survey of all calculators. |
| 2026-12-22 | All methods use the same yearly solar, 8,579 kWh | This compares the savings method only, not the solar estimate. |
| 2026-12-22 | The gap is shown against solar savings and against the total bill change | The shortcut does not say which one it means, and a homeowner would likely read it as the total. |
| 2026-12-22 | 2027 export credits are moved to the 2026 calendar by month, day type and hour | SDG&E sets one price for each. This keeps weekday prices on weekdays. |
| 2026-12-22 | The 5% case raises every import price, the baseline credit and the daily charge, but not export credits | Export credits are locked in by vintage. |
| 2026-12-22 | The main finding compares 232 homes on the total bill drop, not one home on solar savings | The one-home result changes with the home. The total is what a homeowner sees, and it is the fairer test of the shortcut. `docs/findings.md` shows all four versions. |
| 2026-12-22 | The 232 homes are every ResStock home that passes the sample home's rule | Using all of them means none were picked by hand. |
| 2026-12-22 | Every home gets the same 5 kW system | This tests the savings method alone. A real installer would size each home. |
| 2026-12-22 | The better quick guess is a straight line on yearly kWh, fitted on every other home and tested on the rest | One input that is already on a bill keeps it simple. Testing on homes it has not seen is the fair test. |
| 2026-12-22 | Sizes run from 1 to 10 kW. The plan said 3 to 10 | The savings per added kW start to fall before 3 kW, so starting at 3 would miss the answer. |
| 2026-12-22 | Other sizes scale the 5 kW solar data | PVWatts output grows in step with system size. Its results at 3, 5 and 10 kW confirmed this. |
| 2026-12-22 | 9 and 10 kW are marked as over SDG&E's size limit | Schedule NBT, Special Condition 4b: up to 150% of yearly use, with a signed form for anything above the home's current use. SDG&E uses its own production estimate, so the exact limit in kW could differ a little. |
| 2026-12-22 | The year-end surplus adjustment is left out | Schedule NBT, Special Condition 6c takes back credits at SDG&E's average export rate for all net billing customers. That number is not in our sources. It affects sizes from 6 kW up, and some of the 232 homes. |
| 2026-12-22 | The battery holds 13.5 kWh, charges at up to 5 kW and discharges at up to 11.5 kW | These are the data sheet numbers for one common home battery, the Tesla Powerwall 3. It is an example, not a recommendation. |
| 2026-12-22 | 11% of the solar put into the battery is lost, taken when it charges | The same data sheet lists 89% from solar to battery to home. |
| 2026-12-22 | The battery charges only from extra solar, and discharges only from 4 to 9 p.m. to cover the home's own use | It is simple to explain and check, and 4 to 9 p.m. is the most expensive time. A smarter rule could save more, so it is on the Later list. |
| 2026-12-22 | The battery starts January 1 empty. Energy left at 9 p.m. stays in it for the next day | A full battery on day one would add free energy. |
| 2026-12-22 | Battery cost, wear, idle power use and outage backup are left out | The project covers bill effects only. |
| 2026-12-22 | The battery is also run on all 232 homes | Phase 4 showed that one home can mislead. The sample home gets more from a battery than most. |
| 2026-12-22 | The app runs the real model live, from small files in the repo | It cannot drift from the findings, and it needs no API keys. A test checks that they match. |
| 2026-12-22 | The app offers 1 to 8 kW | Larger sizes are over SDG&E's limit for this home. |
| 2026-12-22 | The app has no upload button | A public page should never receive someone's real meter data. |

## Still to decide

Nothing open for Phases 0 to 6.
