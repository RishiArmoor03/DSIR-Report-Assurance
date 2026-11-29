
import pandas as pd
from pathlib import Path
import math

# Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load independently calculated datasets
expected = pd.read_csv(
    DATA_DIR / "sql_expected_metrics.csv"
)

clean = pd.read_csv(
    DATA_DIR / "reporting_clean.csv"
)

# Define matching columns
keys = [
    "college",
    "reporting_period",
    "metric"
]

# Check for duplicate metric records
assert not expected.duplicated(keys).any(), (
    "Duplicate SQL metric records detected!"
)

assert not clean.duplicated(keys).any(), (
    "Duplicate clean report records detected!"
)

# Merge both datasets
comparison = expected.merge(
    clean,
    on=keys,
    how="outer",
    suffixes=("_sql", "_report"),
    indicator=True,
    validate="one_to_one"
)


# ==========================================
# VALIDATE INDIVIDUAL METRICS
# ==========================================

def validate_metric(row):

    # Check missing or unexpected records
    if row["_merge"] == "left_only":
        return "Missing in clean report"

    if row["_merge"] == "right_only":
        return "Missing in SQL results"

    # Check measurement units
    if row["unit_sql"] != row["unit_report"]:
        return "Unit mismatch"

    expected_value = row["expected_value"]
    reported_value = row["reported_value"]

    # Both values are unavailable
    if (
        pd.isna(expected_value)
        and pd.isna(reported_value)
    ):
        return "PASS"

    # Only one value is unavailable
    if (
        pd.isna(expected_value)
        or pd.isna(reported_value)
    ):
        return "Missing value mismatch"

    # Compare numeric values
    if math.isclose(
        expected_value,
        reported_value,
        rel_tol=0,
        abs_tol=0.000001
    ):
        return "PASS"

    return "Value mismatch"


# Apply validation to every metric
comparison["status"] = comparison.apply(
    validate_metric,
    axis=1
)

# Calculate numerical differences
comparison["difference"] = (
    comparison["reported_value"]
    - comparison["expected_value"]
)

# Separate passed and failed records
passed = comparison[
    comparison["status"] == "PASS"
]

failed = comparison[
    comparison["status"] != "PASS"
]

# ==========================================
# DISPLAY VALIDATION SUMMARY
# ==========================================

print("\n" + "=" * 50)
print("SQL METRIC VERIFICATION SUMMARY")
print("=" * 50)

print(f"SQL metric records: {len(expected)}")
print(f"Clean report records: {len(clean)}")
print(f"Total comparisons: {len(comparison)}")
print(f"Passed: {len(passed)}")
print(f"Failed: {len(failed)}")

print("\nValidation results by metric:")

print(
    comparison.groupby(
        ["metric", "status"]
    ).size().to_string()
)

# Export complete verification results
comparison.to_csv(
    DATA_DIR / "sql_verification_results.csv",
    index=False
)

# Display discrepancies if present
if failed.empty:

    print("\nALL SQL VERIFICATION CHECKS PASSED!")
    print("SQL results match the clean report.")
    print("Database metrics are ready for validation.")

else:

    print("\nDISCREPANCIES DETECTED!")

    print(
        failed[
            keys + [
                "expected_value",
                "reported_value",
                "difference",
                "status"
            ]
        ].to_string(index=False)
    )

    raise SystemExit(1)
