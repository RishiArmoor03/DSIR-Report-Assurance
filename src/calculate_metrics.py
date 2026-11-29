
import sqlite3
import pandas as pd
from pathlib import Path

# Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "dsir.db"
SQL_DIR = BASE_DIR / "sql"
DATA_DIR = BASE_DIR / "data"


def execute_query(filename):

    # Read SQL query from file
    query = (SQL_DIR / filename).read_text(
        encoding="utf-8"
    )

    # Connect to database and execute SQL query
    connection = sqlite3.connect(DB_PATH)

    try:
        results = pd.read_sql_query(
            query, connection
        )
        return results

    finally:
        connection.close()


# ==========================================
# CALCULATE ENROLLMENT METRICS
# ==========================================

enrollment_metrics = execute_query(
    "enrollment_metrics.sql"
)

print("\n=== SQL ENROLLMENT METRICS ===")

print(
    f"Total metrics calculated: "
    f"{len(enrollment_metrics)}"
)

print("\nMetrics by college:")

print(
    enrollment_metrics["college"].value_counts()
)

# Display Fall 2026 results
fall_2026 = enrollment_metrics[
    enrollment_metrics["reporting_period"]
    == "Fall 2026"
]

print("\n=== FALL 2026 ENROLLMENT RESULTS ===")

print(fall_2026.to_string(index=False))

# Export SQL results
enrollment_metrics.to_csv(
    DATA_DIR / "sql_enrollment_metrics.csv",
    index=False
)

print("\nSQL enrollment metrics exported successfully!")





# ==========================================
# CALCULATE CREDENTIAL METRICS
# ==========================================

credential_metrics = execute_query(
    "credential_metrics.sql"
)

print("\n=== SQL CREDENTIAL METRICS ===")

print(
    f"Total credential metrics: "
    f"{len(credential_metrics)}"
)

print("\n2025-26 credential results:")

print(
    credential_metrics[
        credential_metrics["reporting_period"]
        == "2025-26"
    ].to_string(index=False)
)

credential_metrics.to_csv(
    DATA_DIR / "sql_credential_metrics.csv",
    index=False
)


# ==========================================
# CALCULATE COURSE SUCCESS METRICS
# ==========================================

course_metrics = execute_query(
    "course_metrics.sql"
)

print("\n=== SQL COURSE SUCCESS METRICS ===")

print(
    f"Total course success metrics: "
    f"{len(course_metrics)}"
)

print("\nFall 2026 course success results:")

print(
    course_metrics[
        course_metrics["reporting_period"]
        == "Fall 2026"
    ].to_string(index=False)
)

course_metrics.to_csv(
    DATA_DIR / "sql_course_metrics.csv",
    index=False
)


# ==========================================
# COMBINE CALCULATED METRICS
# ==========================================

combined_metrics = pd.concat(
    [
        enrollment_metrics,
        credential_metrics,
        course_metrics
    ],
    ignore_index=True
)

print("\n=== COMBINED SQL METRICS ===")

print(
    f"Total metrics calculated so far: "
    f"{len(combined_metrics)}"
)

print("\nMetrics by type:")

print(
    combined_metrics["metric"].value_counts()
)

combined_metrics.to_csv(
    DATA_DIR / "sql_expected_metrics.csv",
    index=False
)

print("\nSQL metrics exported successfully!")




# ==========================================
# CALCULATE RETENTION AND GRADUATION METRICS
# ==========================================

cohort_metrics = execute_query(
    "cohort_metrics.sql"
)

print("\n=== SQL COHORT METRICS ===")

print(
    f"Total cohort metrics: "
    f"{len(cohort_metrics)}"
)

print("\nRetention rate results:")

print(
    cohort_metrics[
        cohort_metrics["metric"]
        == "Retention Rate"
    ].to_string(index=False)
)

print("\nGraduation rate results:")

print(
    cohort_metrics[
        cohort_metrics["metric"]
        == "Graduation Rate"
    ].to_string(index=False)
)

cohort_metrics.to_csv(
    DATA_DIR / "sql_cohort_metrics.csv",
    index=False
)


# ==========================================
# COMBINE ALL SQL METRICS
# ==========================================

all_metrics = pd.concat(
    [
        enrollment_metrics,
        credential_metrics,
        course_metrics,
        cohort_metrics
    ],
    ignore_index=True
)

all_metrics = all_metrics.sort_values(
    ["college", "reporting_period", "metric"]
).reset_index(drop=True)

# Check for duplicate metric records
assert not all_metrics.duplicated(
    ["college", "reporting_period", "metric"]
).any(), "Duplicate SQL metrics detected!"

# Export final expected metrics
all_metrics.to_csv(
    DATA_DIR / "sql_expected_metrics.csv",
    index=False
)

print("\n" + "=" * 50)
print("FINAL SQL METRICS SUMMARY")
print("=" * 50)

print(f"Total metrics calculated: {len(all_metrics)}")

print("\nMetrics by type:")
print(all_metrics["metric"].value_counts())

print("\nMetrics by college:")
print(all_metrics["college"].value_counts())

print("\nUnavailable metric values:")
print(all_metrics["expected_value"].isna().sum())

print("\nDuplicate metric validation: PASSED")

print("\nALL SQL METRICS GENERATED SUCCESSFULLY!")
