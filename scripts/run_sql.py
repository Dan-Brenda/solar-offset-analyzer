"""Run a SQL file on the processed tables and print every result.

Example, from the repo folder:
    .\\.venv\\Scripts\\python.exe scripts\\run_sql.py sql\\summaries.sql
"""

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]

connection = duckdb.connect()
# Each Parquet file becomes a table with the same name.
for path in sorted((ROOT / "data" / "processed").glob("*.parquet")):
    connection.read_parquet(str(path)).create_view(path.stem)

sql = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
for statement in connection.extract_statements(sql):
    print(connection.execute(statement).df().to_string(index=False), end="\n\n")
