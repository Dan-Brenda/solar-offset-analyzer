# Decisions

Every modeling choice and its reason.

## Made

| Date | Decision | Reason |
|---|---|---|
| 2026-12-21 | `data/raw/`, `data/processed/` and `data/personal/` are not committed | Real meter data must never reach the repo. Processed tables could carry it too, and scripts can rebuild them. |
| 2026-12-21 | API keys live in `.env`, which is not committed | The repo is public. |
| 2026-12-21 | Package versions are pinned in `requirements.txt` | Anyone who rebuilds this gets the same results. |

## Still to decide

| Topic | Phase |
|---|---|
| Year of data, and how load, weather and rates line up | 1 |
| Daylight saving hours | 1 |
| Solar system losses, tilt and direction | 1 |
| Export-credit vintage | 1 |
| Rate version (effective date) and holiday list | 1 |
| Which charges are fixed | 2 |
| Netting interval | 3 |
| Battery size, losses and rule | 4 |
