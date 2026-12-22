"""Private files must stay out of git."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "path",
    ["data/raw/meter.csv", "data/processed/load.parquet", "data/personal/me.csv", ".env"],
)
def test_private_path_is_ignored(path):
    result = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT)
    assert result.returncode == 0, f"{path} is not covered by .gitignore"


def test_env_example_has_no_keys():
    for line in (ROOT / ".env.example").read_text().splitlines():
        if line and not line.startswith("#"):
            assert line.endswith("="), "Keys belong in .env, not .env.example"
