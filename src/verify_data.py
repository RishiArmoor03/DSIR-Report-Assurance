
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

results = []


def check(name, condition):
    passed = bool(condition)

    results.append({
        "check": name,
        "status": "PASS" if passed else "FAIL"
    })

    print(f"[{'PASS' if passed else 'FAIL'}] {name}")


# ==========================================
# 1. CHECK REQUIRED FILES
# ==========================================

required_files = [
    "students.csv",
    "enrollment.csv",
    "course_grades.csv",
    "credentials.csv",
    "cohorts.csv",
    "reporting_clean.csv",
    "reporting_output.csv"
]

print("\n=== FILE EXISTENCE ===")

for file in required_files:
    check(
        f"{file} exists",
        (DATA_DIR / file).exists()
    )

if not all(
    (DATA_DIR / file).exists()
    for file in required_files
):
    raise SystemExit("Required datasets are missing.")


# ==========================================
# 2. LOAD DATASETS
# ==========================================

students = pd.read_csv(DATA_DIR / "students.csv")
enrollment = pd.read_csv(DATA_DIR / "enrollment.csv")
grades = pd.read_csv(DATA_DIR / "course_grades.csv")
credentials = pd.read_csv(DATA_DIR / "credentials.csv")
cohorts = pd.read_csv(DATA_DIR / "cohorts.csv")
clean = pd.read_csv(DATA_DIR / "reporting_clean.csv")
report = pd.read_csv(DATA_DIR / "reporting_output.csv")


# ==========================================
# 3. PRIMARY KEY VALIDATION
# ==========================================

print("\n=== PRIMARY KEY VALIDATION ===")

check(
    "Unique student IDs",
    students["student_id"].is_unique
)

check(
    "Unique student-college-term enrollments",
    not enrollment.duplicated(
        ["student_id", "college", "term"]
    ).any()
)

check(
    "Unique course registration IDs",
    grades["registration_id"].is_unique
)

check(
    "Unique credential IDs",
    credentials["credential_id"].is_unique
)

check(
    "Unique cohort records",
    not cohorts.duplicated(
        ["student_id", "college", "cohort_term"]
    ).any()
)


# ==========================================
# 4. REFERENTIAL INTEGRITY
# ==========================================

print("\n=== REFERENTIAL INTEGRITY ===")

valid_ids = set(students["student_id"])

datasets = {
    "Enrollment": enrollment,
    "Course grades": grades,
    "Credentials": credentials,
    "Cohorts": cohorts
}

for name, dataset in datasets.items():

    check(
        f"{name}: valid student IDs",
        dataset["student_id"].isin(valid_ids).all()
    )


# ==========================================
# 5. COLLEGE CONSISTENCY
# ==========================================

print("\n=== COLLEGE CONSISTENCY ===")

college_lookup = students.set_index(
    "student_id"
)["college"]

for name, dataset in datasets.items():

    expected_college = dataset["student_id"].map(
        college_lookup
    )

    check(
        f"{name}: correct college affiliation",
        dataset["college"].eq(expected_college).all()
    )


# ==========================================
# 6. MISSING VALUE VALIDATION
# ==========================================

print("\n=== MISSING VALUE VALIDATION ===")

for name, dataset in {
    "Students": students,
    "Enrollment": enrollment,
    "Course grades": grades,
    "Credentials": credentials
}.items():

    check(
        f"{name}: no missing values",
        not dataset.isna().any().any()
    )

check(
    "Eligible retention outcomes are available",
    cohorts.loc[
        cohorts["retention_eligible"] == 1,
        "retained_flag"
    ].isin([0, 1]).all()
)

check(
    "Ineligible retention outcomes remain null",
    cohorts.loc[
        cohorts["retention_eligible"] == 0,
        "retained_flag"
    ].isna().all()
)

check(
    "Eligible graduation outcomes are available",
    cohorts.loc[
        cohorts["graduation_eligible"] == 1,
        "graduated_flag"
    ].isin([0, 1]).all()
)

check(
    "Ineligible graduation outcomes remain null",
    cohorts.loc[
        cohorts["graduation_eligible"] == 0,
        "graduated_flag"
    ].isna().all()
)


# ==========================================
# 7. ENROLLMENT STATUS VALIDATION
# ==========================================

print("\n=== ENROLLMENT STATUS VALIDATION ===")

expected_status = enrollment["credit_hours"].apply(
    lambda credits: (
        "Full-Time" if credits >= 12 else "Part-Time"
    )
)

check(
    "Correct full-time and part-time classifications",
    enrollment["enrollment_status"]
    .eq(expected_status).all()
)

check(
    "Positive enrollment credit hours",
    enrollment["credit_hours"].gt(0).all()
)


# ==========================================
# 8. CREDIT HOUR RECONCILIATION
# ==========================================

print("\n=== CREDIT HOUR RECONCILIATION ===")

keys = ["student_id", "college", "term"]

enrollment_credits = (
    enrollment.groupby(keys)["credit_hours"]
    .sum()
    .rename("enrollment_credits")
)

course_credits = (
    grades.groupby(keys)["credit_hours"]
    .sum()
    .rename("course_credits")
)

reconciliation = pd.concat(
    [enrollment_credits, course_credits],
    axis=1
)

check(
    "Every enrollment has matching course records",
    not reconciliation.isna().any().any()
)

check(
    "Credit hours match for every student and term",
    reconciliation["enrollment_credits"]
    .eq(reconciliation["course_credits"]).all()
)


# ==========================================
# 9. GRADE VALIDATION
# ==========================================

print("\n=== GRADE VALIDATION ===")

check(
    "Valid course grades",
    grades["grade"].isin(
        ["A", "B", "C", "D", "F", "W"]
    ).all()
)

expected_success = grades["grade"].isin(
    ["A", "B", "C"]
).astype(int)

check(
    "Correct course success flags",
    grades["success_flag"].eq(expected_success).all()
)


# ==========================================
# 10. REPORTING DATA VALIDATION
# ==========================================

print("\n=== REPORTING DATA VALIDATION ===")

report_keys = [
    "college",
    "reporting_period",
    "metric"
]

check(
    "Clean report has unique metric records",
    not clean.duplicated(report_keys).any()
)

check(
    "Test report contains intentional duplicates",
    report.duplicated(report_keys).any()
)

check(
    "Test report contains intentional negative values",
    report["reported_value"].lt(0).any()
)

check(
    "Test report contains invalid percentages",
    (
        (report["unit"] == "Percent")
        & (report["reported_value"] > 100)
    ).any()
)

clean_keys = set(
    clean[report_keys].itertuples(
        index=False, name=None
    )
)

test_keys = set(
    report[report_keys].itertuples(
        index=False, name=None
    )
)

check(
    "Test report contains a missing metric",
    bool(clean_keys - test_keys)
)

check(
    "Test report contains an unexpected metric",
    bool(test_keys - clean_keys)
)


# ==========================================
# 11. FINAL VALIDATION SUMMARY
# ==========================================

results_df = pd.DataFrame(results)

passed = results_df["status"].eq("PASS").sum()
failed = results_df["status"].eq("FAIL").sum()

print("\n" + "=" * 50)
print("FINAL DATA VALIDATION SUMMARY")
print("=" * 50)

print(f"Total checks: {len(results_df)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

print("\nDataset record counts:")

for name, dataset in {
    "Students": students,
    "Enrollment": enrollment,
    "Course grades": grades,
    "Credentials": credentials,
    "Cohorts": cohorts,
    "Clean report": clean,
    "Test report": report
}.items():

    print(f"{name}: {len(dataset):,}")

results_df.to_csv(
    DATA_DIR / "data_verification_results.csv",
    index=False
)

if failed == 0:
    print("\nALL DATA VERIFICATION CHECKS PASSED!")
    print("Datasets are ready for SQL import.")
else:
    print("\nDATA VERIFICATION FAILED.")
    print("Review failed checks before SQL import.")
    raise SystemExit(1)
