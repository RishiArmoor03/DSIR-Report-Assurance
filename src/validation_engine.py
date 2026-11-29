
import pandas as pd
import math

# Columns used to uniquely identify a metric
KEYS = [
    "college",
    "reporting_period",
    "metric"
]


def validate_report(expected, report):

    expected = expected.copy()
    report = report.copy()

    results = []

    # Required columns
    required_columns = KEYS + [
        "reported_value",
        "unit"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in report.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if report[KEYS].isna().any().any():
        raise ValueError(
            "Report contains missing matching keys."
        )

    if expected.duplicated(KEYS).any():
        raise ValueError(
            "Expected SQL metrics contain duplicate keys."
        )

    # Create a reusable function to record results
    def add_result(
        college,
        period,
        metric,
        expected_value,
        reported_value,
        unit,
        status,
        error_type,
        severity,
        message
    ):

        results.append({
            "college": college,
            "reporting_period": period,
            "metric": metric,
            "expected_value": expected_value,
            "reported_value": reported_value,
            "unit": unit,
            "status": status,
            "error_type": error_type,
            "severity": severity,
            "message": message
        })

    # ==========================================
    # 1. DETECT DUPLICATE RECORDS
    # ==========================================

    duplicate_mask = report.duplicated(
        KEYS, keep=False
    )

    duplicates = report[duplicate_mask]

    for key, records in duplicates.groupby(KEYS):

        college, period, metric = key

        add_result(
            college,
            period,
            metric,
            None,
            records["reported_value"].iloc[0],
            records["unit"].iloc[0],
            "FAIL",
            "Duplicate Record",
            "High",
            f"Metric appears {len(records)} times."
        )

    # Remove ambiguous duplicate metrics
    report = report.loc[~duplicate_mask].copy()

    duplicate_keys = set(
        duplicates[KEYS].itertuples(
            index=False, name=None
        )
    )

    # Avoid reporting duplicates as missing metrics
    expected = expected.loc[
        ~expected[KEYS].apply(
            tuple, axis=1
        ).isin(duplicate_keys)
    ].copy()

    # ==========================================
    # 2. MATCH EXPECTED AND REPORTED METRICS
    # ==========================================

    comparison = expected.merge(
        report,
        on=KEYS,
        how="outer",
        suffixes=("_sql", "_report"),
        indicator=True,
        validate="one_to_one"
    )

    # ==========================================
    # 3. APPLY VALIDATION RULES
    # ==========================================

    for _, row in comparison.iterrows():

        college = row["college"]
        period = row["reporting_period"]
        metric = row["metric"]

        expected_value = row["expected_value"]
        reported_value = row["reported_value"]

        unit = (
            row["unit_sql"]
            if pd.notna(row["unit_sql"])
            else row["unit_report"]
        )

        status = "FAIL"
        severity = "High"

        if row["_merge"] == "left_only":

            error_type = "Missing Metric"
            message = "Required metric is absent."

        elif row["_merge"] == "right_only":

            error_type = "Unexpected Metric"
            severity = "Medium"
            message = "Metric not found in expected results."

        elif row["unit_sql"] != row["unit_report"]:

            error_type = "Unit Mismatch"
            message = "Reported measurement unit is incorrect."

        elif (
            pd.isna(expected_value)
            and pd.isna(reported_value)
        ):

            status = "PASS"
            error_type = "None"
            severity = "None"
            message = "Both values are unavailable."

        elif pd.isna(reported_value):

            error_type = "Missing Value"
            message = "Required reported value is blank."

        else:

            # Convert reported value to a number
            numeric_value = pd.to_numeric(
                reported_value,
                errors="coerce"
            )

            if (
                pd.isna(numeric_value)
                or not math.isfinite(numeric_value)
            ):

                error_type = "Invalid Numeric Value"
                message = "Reported value must be numeric."

            elif numeric_value < 0:

                error_type = "Negative Value"
                message = "Metric cannot be negative."

            elif (
                unit == "Percent"
                and numeric_value > 100
            ):

                error_type = "Invalid Percentage"
                message = "Percentage cannot exceed 100."

            elif pd.isna(expected_value):

                error_type = "Premature Reporting"
                message = (
                    "A value was reported for an "
                    "unavailable metric."
                )

            elif not math.isclose(
                expected_value,
                numeric_value,
                rel_tol=0,
                abs_tol=0.000001
            ):

                error_type = "Value Mismatch"

                difference = (
                    numeric_value - expected_value
                )

                message = (
                    f"Reported value differs from "
                    f"SQL by {difference:,.2f}."
                )

            else:

                status = "PASS"
                error_type = "None"
                severity = "None"
                message = "Reported value matches SQL."

        add_result(
            college,
            period,
            metric,
            expected_value,
            reported_value,
            unit,
            status,
            error_type,
            severity,
            message
        )

    # ==========================================
    # 4. PREPARE FINAL RESULTS
    # ==========================================

    results_df = pd.DataFrame(results)

    results_df["difference"] = (
        pd.to_numeric(
            results_df["reported_value"],
            errors="coerce"
        )
        - pd.to_numeric(
            results_df["expected_value"],
            errors="coerce"
        )
    ).round(6)

    return results_df.sort_values(
        ["status", "college", "reporting_period", "metric"]
    ).reset_index(drop=True)
