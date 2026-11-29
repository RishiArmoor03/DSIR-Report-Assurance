
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "dsir.db"
SQL_DIR = BASE_DIR / "sql"


def get_expected_metrics():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run create_database.py first."
        )

    query_files = [
        "enrollment_metrics.sql",
        "credential_metrics.sql",
        "course_metrics.sql",
        "cohort_metrics.sql"
    ]

    results = []

    connection = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    try:

        for filename in query_files:

            query = (
                SQL_DIR / filename
            ).read_text(encoding="utf-8")

            df = pd.read_sql_query(
                query,
                connection
            )

            results.append(df)

    finally:
        connection.close()

    expected_metrics = pd.concat(
        results,
        ignore_index=True
    )

    return expected_metrics.sort_values(
        ["college", "reporting_period", "metric"]
    ).reset_index(drop=True)
