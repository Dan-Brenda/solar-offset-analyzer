"""Choose ResStock homes by rule, and read only the columns we need."""

import io

import pandas as pd
import requests

from offset.load import TOTAL_KWH

RELEASE = (
    "https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/"
    "end-use-load-profiles-for-us-building-stock/2025/resstock_amy2018_release_1/"
)
HOME_LIST_URL = (
    RELEASE + "metadata_and_annual_results/by_state/full/parquet/state=CA/CA_upgrade0.parquet"
)
HOME_URL = RELEASE + "timeseries_individual_buildings/by_state/upgrade=0/state=CA/{}-0.parquet"

# Owner-occupied houses in the city of San Diego with gas heat, central air,
# and no pool, solar or electric car.
RULE = {
    "in.city": "CA, San Diego",
    "in.geometry_building_type_recs": "Single-Family Detached",
    "in.vacancy_status": "Occupied",
    "in.tenure": "Owner",
    "in.heating_fuel": "Natural Gas",
    "in.water_heater_fuel": "Natural Gas",
    "in.hvac_cooling_type": "Central AC",
    "in.misc_pool": "None",
    "in.has_pv": "No",
    "in.electric_vehicle_ownership": "No",
}


def matching_homes(home_list):
    """Return the homes that pass every part of the rule."""
    for column, value in RULE.items():
        home_list = home_list[home_list[column] == value]
    return home_list


class WebFile(io.RawIOBase):
    """Read parts of a file on the web without downloading all of it.

    Each home's file is about 6 MB with 192 columns, and we need 2 of them.
    """

    def __init__(self, url, session):
        self.url, self.session, self.place = url, session, 0
        answer = session.head(url, timeout=60)
        answer.raise_for_status()
        self.size = int(answer.headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.place

    def seek(self, offset, whence=0):
        self.place = offset + {0: 0, 1: self.place, 2: self.size}[whence]
        return self.place

    def read(self, count=-1):
        end = self.size if count < 0 else min(self.place + count, self.size)
        if end <= self.place:
            return b""
        headers = {"Range": f"bytes={self.place}-{end - 1}"}
        answer = self.session.get(self.url, headers=headers, timeout=60)
        answer.raise_for_status()
        if len(answer.content) != end - self.place:
            raise OSError("the download was cut off")
        self.place = end
        return answer.content


def download_home(home_id):
    """Return one home's 15-minute use."""
    with requests.Session() as session:
        file = WebFile(HOME_URL.format(home_id), session)
        return pd.read_parquet(file, columns=["timestamp", TOTAL_KWH])
