"""Import price tests, checked against SDG&E's printed sheets and calendar."""

from datetime import date
from pathlib import Path

import pytest

from offset.rates import holidays, hourly_prices, read_energy_rates, tou_period

RATES = Path(__file__).resolve().parents[1] / "data" / "rates" / "sdge_energy_rates_2026.csv"
HOLIDAYS = holidays(2026)


@pytest.fixture(scope="module")
def energy_rates():
    return read_energy_rates(RATES)


def test_2026_holidays():
    assert HOLIDAYS == {
        date(2026, 1, 1),
        date(2026, 2, 16),
        date(2026, 5, 25),
        date(2026, 7, 4),
        date(2026, 9, 7),
        date(2026, 11, 11),
        date(2026, 11, 26),
        date(2026, 12, 25),
    }


def test_sunday_holiday_also_covers_monday():
    assert date(2027, 7, 5) in holidays(2027)


@pytest.mark.parametrize(
    "day, hour, expected",
    [
        (date(2026, 1, 14), 5, "super_off_peak"),  # weekday, before 6 a.m.
        (date(2026, 1, 14), 6, "off_peak"),
        (date(2026, 1, 14), 11, "off_peak"),  # midday, January
        (date(2026, 3, 11), 11, "super_off_peak"),  # midday, March
        (date(2026, 4, 30), 11, "super_off_peak"),  # midday, last day of April
        (date(2026, 5, 1), 11, "super_off_peak"),  # midday, first day of the new hours
        (date(2026, 12, 16), 11, "super_off_peak"),  # midday, December, new hours
        (date(2026, 12, 16), 14, "off_peak"),
        (date(2026, 7, 15), 15, "off_peak"),
        (date(2026, 7, 15), 16, "on_peak"),
        (date(2026, 7, 15), 20, "on_peak"),
        (date(2026, 7, 15), 21, "off_peak"),
        (date(2026, 1, 17), 13, "super_off_peak"),  # Saturday
        (date(2026, 1, 17), 14, "off_peak"),
        (date(2026, 1, 17), 17, "on_peak"),
        (date(2026, 11, 26), 9, "super_off_peak"),  # Thanksgiving
    ],
)
def test_tou_period(day, hour, expected):
    assert tou_period(day, hour, HOLIDAYS) == expected


@pytest.mark.parametrize(
    "rate, time, price",
    [
        # Each price is the "Total Electric Rate" printed on SDG&E's sheet.
        ("TOU-DR1", "2026-03-31 17:00", 0.62200),  # last day of the 1/1 sheet
        ("TOU-DR1", "2026-04-01 17:00", 0.62127),  # first day of the 4/1 sheet
        ("TOU-DR1", "2026-06-01 17:00", 0.68459),  # 6/1 sheet, summer starts
        ("TOU-DR1", "2026-08-01 17:00", 0.69135),  # 8/1 sheet
        ("EV-TOU-5", "2026-08-03 17:00", 0.80205),
        ("EV-TOU-5", "2026-08-03 11:00", 0.13090),
        ("EV-TOU-5", "2026-11-02 08:00", 0.46566),  # winter on the 8/1 sheet
    ],
)
def test_price_matches_printed_sheet(energy_rates, rate, time, price):
    table = hourly_prices(energy_rates, rate, 2026)
    row = table[table["timestamp_local"] == time]
    assert row["price_per_kwh"].tolist() == [price]


def test_typing_mistake_is_caught(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text(RATES.read_text().replace("0.15260", "0.15620", 1))
    with pytest.raises(ValueError, match="do not add up"):
        read_energy_rates(bad)
