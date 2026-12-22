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
| 2026-12-22 | Non-bypassable charges are public purpose, nuclear decommissioning, competition transition, and wildfire fund with DWR bond | These are the four charges in the state's net billing rules, read from the PG&E and SCE tariffs. SDG&E's own net billing sheet still has to be checked in Phase 3. |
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

## Still to decide

| Topic | Phase |
|---|---|
| Baseline allowance for the home (climate zone, heating type) | 2 |
| City of San Diego franchise fee: apply it or not, and the current percentage | 2 |
| Which charges are fixed | 2 |
| Non-bypassable charges on SDG&E's own net billing sheet | 3 |
| Netting interval | 3 |
| Battery size, losses and rule | 5 |
