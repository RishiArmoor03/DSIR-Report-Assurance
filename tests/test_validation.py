
import pandas as pd
import pytest
from pathlib import Path

from src.validation_engine import validate_report
from src.database_service import get_expected_metrics

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

KEYS = [
    "college",
    "reporting_period",
    "metric"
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
# DATABASE TESTS
# ==========================================

def test_expected_metric_count(expected):

    assert len(expected) == 228


def test_no_duplicate_sql_metrics(expected):

    assert not expected.duplicated(KEYS).any()


# ==========================================
# COMPLETE REPORT TESTS
# ==========================================

def test_clean_report(expected, clean_report):

    results = validate_report(
        expected, clean_report
    )

    assert len(results) == 228

    assert (
        results["status"] == "PASS"
    ).sum() == 228

    assert (
        results["status"] == "FAIL"
    ).sum() == 0


def test_incorrect_report(expected, incorrect_report):

    results = validate_report(
        expected, incorrect_report
    )

    assert len(results) == 229

    assert (
        results["status"] == "PASS"
    ).sum() == 221

    assert (
        results["status"] == "FAIL"
    ).sum() == 8


# ==========================================
# INDIVIDUAL ERROR DETECTION TESTS
# ==========================================

@pytest.mark.parametrize(
    "college,period,metric,error_type",
    [
        (
            "FRCC",
            "Fall 2026",
            "Enrollment Headcount",
            "Value Mismatch"
        ),
        (
            "FRCC",
            "Fall 2025",
            "Retention Rate",
            "Value Mismatch"
        ),
        (
            "LCC",
            "Fall 2026",
            "Enrollment Headcount",
            "Duplicate Record"
        ),
        (
            "LCC",
            "2025-26",
            "Credentials Awarded",
            "Missing Metric"
        ),
        (
            "OC",
            "Fall 2026",
            "Part-Time Enrollment",
            "Negative Value"
        ),
        (
            "OC",
            "Fall 2026",
            "Graduation Rate",
            "Premature Reporting"
        ),
        (
            "FRCC",
            "Fall 2026",
            "Unrecognized Student Count",
            "Unexpected Metric"
        ),
        (
            "OC",
            "Fall 2025",
            "Course Success Rate",
            "Invalid Percentage"
        )
    ]
)

def test_error_detection(
    expected,
    incorrect_report,
    college,
    period,
    metric,
    error_type
):

    results = validate_report(
        expected,
        incorrect_report
    )

    matching = results[
        (results["college"] == college)
        & (results["reporting_period"] == period)
        & (results["metric"] == metric)
    ]

    assert len(matching) == 1

    assert matching.iloc[0]["status"] == "FAIL"

    assert (
        matching.iloc[0]["error_type"]
        == error_type
    )


# ==========================================
# ADDITIONAL VALIDATION RULES
# ==========================================

def test_unit_mismatch(expected, clean_report):

    clean_report.loc[0, "unit"] = "Invalid Unit"

    results = validate_report(
        expected, clean_report
    )

    assert (
        results["error_type"] == "Unit Mismatch"
    ).sum() == 1


def test_missing_value(expected, clean_report):

    index = clean_report[
        "reported_value"
    ].first_valid_index()

    clean_report.loc[
        index, "reported_value"
    ] = None

    results = validate_report(
        expected, clean_report
    )

    assert (
        results["error_type"] == "Missing Value"
    ).sum() == 1


def test_invalid_numeric_value(expected, clean_report):

    clean_report["reported_value"] = (
        clean_report["reported_value"].astype(object)
    )

    index = clean_report[
        "reported_value"
    ].first_valid_index()

    clean_report.loc[
        index, "reported_value"
    ] = "Invalid Text"

    results = validate_report(
        expected, clean_report
    )

    assert (
        results["error_type"]
        == "Invalid Numeric Value"
    ).sum() == 1


def test_missing_required_column(
    expected, clean_report
):

    invalid_report = clean_report.drop(
        columns=["metric"]
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns"
    ):

        validate_report(
            expected, invalid_report
        )
