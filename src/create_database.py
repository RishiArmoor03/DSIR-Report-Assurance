
import sqlite3
import pandas as pd
from pathlib import Path

# Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "database"
SQL_DIR = BASE_DIR / "sql"

DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "dsir.db"

# Define source tables in dependency order
tables = {
    "students": "students.csv",
    "enrollment": "enrollment.csv",
    "course_grades": "course_grades.csv",
    "credentials": "credentials.csv",
    "cohorts": "cohorts.csv"
}

# Connect to the database
connection = sqlite3.connect(DB_PATH)

try:

    # Enable foreign key enforcement
    connection.execute("PRAGMA foreign_keys = ON")

    # Read and execute the SQL schema
    schema = (
        SQL_DIR / "schema.sql"
    ).read_text(encoding="utf-8")

    connection.executescript(schema)

    print("Database tables created successfully!")

    print("\n=== IMPORTING SOURCE DATA ===")

    total_records = 0

    # Import all datasets as one transaction
    with connection:

        # Clear old records in reverse dependency order
        for table in reversed(list(tables)):
            connection.execute(
                f"DELETE FROM {table}"
            )

        # Import new records
        for table, filename in tables.items():

            df = pd.read_csv(DATA_DIR / filename)

            # Convert missing values to SQL NULL
            df = df.astype(object).where(
                pd.notna(df), None
            )

            columns = ", ".join(
                f'"{column}"'
                for column in df.columns
            )

            placeholders = ", ".join(
                ["?"] * len(df.columns)
            )

            query = (
                f"INSERT INTO {table} "
                f"({columns}) "
                f"VALUES ({placeholders})"
            )

            connection.executemany(
                query,
                df.itertuples(
                    index=False, name=None
                )
            )

            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            total_records += count

            print(f"{table}: {count:,} records imported")

        # Validate database structure
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        # Check table relationships
        foreign_key_errors = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if integrity != "ok" or foreign_key_errors:
            raise RuntimeError(
                "Database validation failed."
            )

    print("\n=== DATABASE SUMMARY ===")

    print(f"Total tables: {len(tables)}")
    print(f"Total records: {total_records:,}")
    print(f"Database integrity: {integrity}")

    print(
        f"Foreign key violations: "
        f"{len(foreign_key_errors)}"
    )

    print(f"\nDatabase location: {DB_PATH}")

    print("\nDATABASE IMPORT COMPLETED SUCCESSFULLY!")

finally:
    connection.close()

