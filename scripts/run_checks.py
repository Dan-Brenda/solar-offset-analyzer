"""Run sql/checks.sql on the processed tables.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\run_checks.py
"""

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]


def main():
    connection = duckdb.connect()
    # Each Parquet file becomes a table with the same name.
    for path in sorted((ROOT / "data" / "processed").glob("*.parquet")):
        connection.read_parquet(str(path)).create_view(path.stem)

    sql = (ROOT / "sql" / "checks.sql").read_text(encoding="utf-8")
    results = connection.execute(sql).df()
    print(results.to_string(index=False))

    passed = len(results) > 0 and (results["result"] == "PASS").all()
    print("\nAll checks passed." if passed else "\nSomething failed. Do not use the data yet.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
