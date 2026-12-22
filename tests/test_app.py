"""The app must run from repo files alone and agree with the findings."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from offset.sample import SAMPLE, bills_without_solar, quick_guess, read_sample, run_sample

APP = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"


@pytest.fixture(scope="module")
def sample():
    return read_sample()


def open_app():
    app = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not app.exception
    return app


def test_app_numbers_match_the_findings(sample):
    year = bills_without_solar(sample).groupby("rate")["total"].sum()
    assert year["TOU-DR1"] == pytest.approx(5436.98)
    assert year["EV-TOU-5"] == pytest.approx(5037.84)
    flows, solar = run_sample(sample, 5, False)
    assert solar["total"].sum() == pytest.approx(3309.76)
    assert run_sample(sample, 5, True)[1]["total"].sum() == pytest.approx(1782.48)
    made = flows["kwh_produced"].sum()
    assert quick_guess(sample, year["TOU-DR1"], made) == pytest.approx(2254.79, abs=0.005)


def test_app_opens_and_shows_the_bill():
    values = [metric.value for metric in open_app().metric]
    assert values == ["$5,437", "$3,310", "$2,127"]


def test_battery_switch_changes_the_bill():
    app = open_app()
    app.toggle[0].set_value(True).run()
    assert not app.exception
    assert app.metric[1].value == "$1,782"


@pytest.mark.parametrize("size", [1.0, 8.0])
@pytest.mark.parametrize("battery", [False, True])
def test_smallest_and_largest_sizes_work(size, battery):
    app = open_app()
    app.slider[0].set_value(size)
    app.toggle[0].set_value(battery).run()
    assert not app.exception
    assert len(app.info) == (1 if size == 8.0 else 0)


def test_every_page_says_it_is_not_advice():
    assert any("not advice" in caption.value for caption in open_app().caption)


def test_public_files_hold_only_the_sample_home():
    # The files in the repo are exactly these, and the hours are the modeled home's.
    names = {path.name for path in SAMPLE.iterdir()}
    assert names == {
        "README.md", "home_july_hourly.csv", "app_hours.parquet",
        "app_prices.parquet", "app_homes.csv", "app_sizes.csv",
    }
    hours = pd.read_parquet(SAMPLE / "app_hours.parquet")
    assert len(hours) == 8760
    assert hours["kwh_used"].sum() == pytest.approx(10124, abs=1)
