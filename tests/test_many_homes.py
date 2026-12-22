"""Tests for choosing homes, partial downloads and the chart."""

import pandas as pd
import pytest

from offset.chart import many_homes_svg
from offset.homes import RULE, WebFile, matching_homes


def test_only_homes_that_pass_every_rule_are_kept():
    good = {**RULE, "bldg_id": 1}
    pool = {**RULE, "bldg_id": 2, "in.misc_pool": "Has Pool"}
    renter = {**RULE, "bldg_id": 3, "in.tenure": "Renter"}
    homes = matching_homes(pd.DataFrame([good, pool, renter]))
    assert homes["bldg_id"].tolist() == [1]


class FakeAnswer:
    def __init__(self, content=b"", size=0):
        self.content, self.headers = content, {"Content-Length": str(size)}

    def raise_for_status(self):
        pass


class FakeSession:
    """Acts like a web server that holds one small file."""

    data = b"0123456789"

    def head(self, url, timeout):
        return FakeAnswer(size=len(self.data))

    def get(self, url, headers, timeout):
        first, last = headers["Range"].removeprefix("bytes=").split("-")
        return FakeAnswer(self.data[int(first) : int(last) + 1])


def test_parts_of_a_web_file():
    file = WebFile("https://example.com/file", FakeSession())
    file.seek(-3, 2)
    assert file.read() == b"789"
    file.seek(2)
    assert file.read(4) == b"2345"
    assert file.tell() == 6


def test_chart_has_one_dot_per_home():
    homes = pd.DataFrame({"model_total": [1000.0, 4000.0], "shortcut": [2200.0, 2250.0]})
    assert many_homes_svg(homes).count("<circle") == 2


def test_home_off_the_chart_is_caught():
    homes = pd.DataFrame({"model_total": [9000.0], "shortcut": [2200.0]})
    with pytest.raises(ValueError, match="does not fit"):
        many_homes_svg(homes)
