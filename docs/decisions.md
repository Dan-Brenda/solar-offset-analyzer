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

## Still to decide

| Topic | Phase |
|---|---|
| How the load and weather years line up with 2026 | 1 |
| Daylight saving hours in the load and solar data | 1 |
| Solar system losses, tilt and direction | 1 |
| Baseline allowance for the home (climate zone, heating type) | 2 |
| City of San Diego franchise fee: apply it or not, and the current percentage | 2 |
| Which charges are fixed | 2 |
| Non-bypassable charges on SDG&E's own net billing sheet | 3 |
| Netting interval | 3 |
| Battery size, losses and rule | 5 |
