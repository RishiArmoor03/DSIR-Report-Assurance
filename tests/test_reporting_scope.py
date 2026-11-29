
import pandas as pd
import pytest
from pathlib import Path

from src.database_service import get_expected_metrics
from src.validation_engine import validate_report


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

ENROLLMENT_METRICS = [
    "Enrollment Headcount",
    "Full-Time Enrollment",
    "Part-Time Enrollment",
    "Credit Hours",
    "FTE"
]


# ==========================================
# TEST FIXTURES
# ==========================================

@pytest.fixture(scope="module")
def expected():
    return get_expected_metrics()


@pytest.fixture
def clean_report():
    return pd.read_csv(
        DATA_DIR / "reporting_clean.csv"
    )


@pytest.fixture
def incorrect_report():
    return pd.read_csv(
        DATA_DIR / "reporting_output.csv"
    )


# ==========================================
# SCOPE FILTERING HELPER
# ==========================================

def apply_scope(df, colleges, periods, metrics):

    return df[
        df["college"].isin(colleges)
        & df["reporting_period"].isin(periods)
        & df["metric"].isin(metrics)
    ].copy()


# ==========================================
# TEST 1: CLEAN CUSTOM SCOPE
# ==========================================

def test_clean_custom_scope(expected, clean_report):

    colleges = ["FRCC"]
    periods = ["Fall 2026"]

    scoped_expected = apply_scope(
        expected, colleges, periods,
        ENROLLMENT_METRICS
    )

    scoped_report = apply_scope(
        clean_report, colleges, periods,
        ENROLLMENT_METRICS
    )

    results = validate_report(
        scoped_expected, scoped_report
    )

    assert len(results) == 5
    assert results["status"].eq("PASS").sum() == 5
    assert results["status"].eq("FAIL").sum() == 0


# ==========================================
# TEST 2: INCORRECT CUSTOM SCOPE
# ==========================================

def test_incorrect_custom_scope(
    expected, incorrect_report
):

    colleges = ["FRCC"]
    periods = ["Fall 2026"]

    scoped_expected = apply_scope(
        expected, colleges, periods,
        ENROLLMENT_METRICS
    )

    scoped_report = apply_scope(
        incorrect_report, colleges, periods,
        ENROLLMENT_METRICS
    )

    results = validate_report(
        scoped_expected, scoped_report
    )

    assert len(results) == 5
    assert results["status"].eq("PASS").sum() == 4
    assert results["status"].eq("FAIL").sum() == 1


# ==========================================
# TEST 3: EXCLUDED RECORDS
# ==========================================

def test_excluded_records(incorrect_report):

    scoped_report = apply_scope(
        incorrect_report,
        ["FRCC"],
        ["Fall 2026"],
        ENROLLMENT_METRICS
    )

    excluded = (
        len(incorrect_report) - len(scoped_report)
    )

    assert len(scoped_report) == 5
    assert excluded == 224


# ==========================================
# TEST 4: SINGLE METRIC VALIDATION
# ==========================================

def test_single_metric(expected, incorrect_report):

    scoped_expected = apply_scope(
        expected,
        ["FRCC"],
        ["Fall 2026"],
        ["FTE"]
    )

    scoped_report = apply_scope(
        incorrect_report,
        ["FRCC"],
        ["Fall 2026"],
        ["FTE"]
    )

    results = validate_report(
        scoped_expected, scoped_report
    )

    assert len(results) == 1
    assert results.iloc[0]["status"] == "PASS"


# ==========================================
# TEST 5: MISSING METRIC WITHIN SCOPE
# ==========================================

def test_missing_metric_within_scope(
    expected, incorrect_report
):

    scoped_expected = apply_scope(
        expected,
        ["LCC"],
        ["2025-26"],
        ["Credentials Awarded"]
    )

    scoped_report = apply_scope(
        incorrect_report,
        ["LCC"],
        ["2025-26"],
        ["Credentials Awarded"]
    )

    results = validate_report(
        scoped_expected, scoped_report
    )

    assert len(results) == 1
    assert results.iloc[0]["status"] == "FAIL"
    assert (
        results.iloc[0]["error_type"]
        == "Missing Metric"
    )


# ==========================================
# TEST 6: MULTIPLE COLLEGES
# ==========================================

def test_multiple_colleges(
    expected, incorrect_report
):

    scoped_expected = apply_scope(
        expected,
        ["FRCC", "LCC", "OC"],
        ["Fall 2026"],
        ["Enrollment Headcount"]
    )

    scoped_report = apply_scope(
        incorrect_report,
        ["FRCC", "LCC", "OC"],
        ["Fall 2026"],
        ["Enrollment Headcount"]
    )

    results = validate_report(
        scoped_expected, scoped_report
    )

    assert len(results) == 3
    assert results["status"].eq("PASS").sum() == 1
    assert results["status"].eq("FAIL").sum() == 2
