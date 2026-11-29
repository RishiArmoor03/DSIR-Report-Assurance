
import pandas as pd
from pathlib import Path
from validation_engine import validate_report

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load SQL-calculated expected results
expected = pd.read_csv(
    DATA_DIR / "sql_expected_metrics.csv"
)

# Load report containing intentional errors
report = pd.read_csv(
    DATA_DIR / "reporting_output.csv"
)

# Execute validation engine
results = validate_report(expected, report)

# Separate passed and failed metrics
passed = results[
    results["status"] == "PASS"
]

failed = results[
    results["status"] == "FAIL"
]

# Display summary
print("\n" + "=" * 50)
print("DSIR REPORT ASSURANCE")
print("REPORT VALIDATION SUMMARY")
print("=" * 50)

print(f"Expected SQL records: {len(expected)}")
print(f"Submitted report records: {len(report)}")
print(f"Total validation results: {len(results)}")
print(f"Passed: {len(passed)}")
print(f"Failed: {len(failed)}")

print("\nErrors by type:")

print(
    failed["error_type"].value_counts()
)

print("\n=== DETECTED EXCEPTIONS ===")

print(
    failed[[
        "college",
        "reporting_period",
        "metric",
        "expected_value",
        "reported_value",
        "error_type"
    ]].to_string(index=False)
)

# Export all validation results
results.to_csv(
    DATA_DIR / "validation_results.csv",
    index=False
)

# Export exceptions only
failed.to_csv(
    DATA_DIR / "validation_exceptions.csv",
    index=False
)

print("\nValidation reports exported successfully!")
