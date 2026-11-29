
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from io import BytesIO
from datetime import datetime

from src.database_service import get_expected_metrics
from src.validation_engine import validate_report


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DSIR Report Assurance",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

COLORS = {
    "PASS": "#269B78",
    "FAIL": "#D65C5C"
}

COLLEGES = {
    "FRCC": "Front Range Community College",
    "LCC": "Lamar Community College",
    "OC": "Otero College"
}


# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stMetric"] {
    background-color: #F0F4F8;
    border: 1px solid #DCE4EB;
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    font-weight: 700;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #DCE4EB;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "results" not in st.session_state:
    st.session_state.results = None

if "report_name" not in st.session_state:
    st.session_state.report_name = None

if "validation_time" not in st.session_state:
    st.session_state.validation_time = None


# ==========================================
# DATABASE CONNECTION
# ==========================================

try:
    expected = get_expected_metrics()
    database_connected = True

except Exception as error:
    database_connected = False
    expected = pd.DataFrame()
    database_error = str(error)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.title("🛡️ DSIR")
    st.markdown("**Report Assurance**")

    st.caption(
        "Institutional Research & Data Quality"
    )

    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Overview",
            "Report Validation",
            "Exceptions",
            "Data Dictionary",
            "About Project"
        ]
    )

    st.divider()

    st.markdown("**Database Status**")

    if database_connected:
        st.success("Connected — Read Only")
        st.caption(
            f"{len(expected)} expected metric records"
        )
        st.caption("3 supported institutions")
        st.caption("10 institutional metrics")
    else:
        st.error("Database unavailable")

    st.divider()

    st.caption("INDEPENDENT PROOF OF CONCEPT")
    st.caption("Version 1.0.0")
    st.caption("Synthetic demonstration data only")


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def show_header(title, description):

    st.title(title)
    st.caption(description)
    st.divider()


def csv_download(df):

    return df.to_csv(
        index=False
    ).encode("utf-8")


def excel_download(results):

    output = BytesIO()

    exceptions = results[
        results["status"] == "FAIL"
    ]

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        results.to_excel(
            writer,
            sheet_name="All Results",
            index=False
        )

        exceptions.to_excel(
            writer,
            sheet_name="Exceptions",
            index=False
        )

    return output.getvalue()


def show_summary(results):

    details = st.session_state.get("scope_details")
    if details:
        st.info(
            f"{details['mode']} | "
            f"Expected SQL records: {details['expected']} | "
            f"Submitted records: {details['submitted']} | "
            f"Within scope: {details['included']} | "
            f"Excluded (not validated): {details['excluded']}"
        )

    total = len(results)

    passed = int(
        results["status"].eq("PASS").sum()
    )

    failed = int(
        results["status"].eq("FAIL").sum()
    )

    pass_rate = (
        passed / total * 100
        if total else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Comparisons", total)
    c2.metric("Passed", passed)
    c3.metric("Exceptions", failed)
    c4.metric("Pass Rate", f"{pass_rate:.2f}%")

    if failed == 0:
        st.success("All reporting metrics passed.")
    else:
        st.error(
            f"{failed} exceptions require review "
            "before report release."
        )


# ==========================================
# PAGE 1: OVERVIEW
# ==========================================

if page == "Overview":

    show_header(
        "Validation Overview",
        "Monitor institutional reporting accuracy "
        "across three colleges."
    )

    st.subheader("Supported Institutions")

    c1, c2, c3 = st.columns(3)

    c1.info("Front Range Community College")
    c2.info("Lamar Community College")
    c3.info("Otero College")

    if st.session_state.results is None:

        st.subheader("Welcome to DSIR Report Assurance")

        st.write(
            "Validate institutional reports against "
            "independently calculated SQL metrics."
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Institutions", 3)
        c2.metric("Available Metrics", 10)
        c3.metric("Expected Records", len(expected))
        c4.metric("Validation Rules", 10)

        st.info(
            "Open Report Validation from the sidebar "
            "to upload or test a report."
        )

    else:

        results = st.session_state.results

        st.caption(
            f"Latest report: "
            f"{st.session_state.report_name} | "
            f"{st.session_state.validation_time}"
        )

        show_summary(results)

        st.divider()

        left, right = st.columns(2)

        with left:

            st.subheader("Validation Performance")

            status_summary = (
                results["status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Count")
            )

            fig = px.pie(
                status_summary,
                names="Status",
                values="Count",
                hole=0.70,
                color="Status",
                color_discrete_map=COLORS
            )

            fig.update_layout(
                margin=dict(
                    t=20, b=20, l=20, r=20
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            st.subheader("Validation by College")

            college_summary = (
                results.groupby(
                    ["college", "status"]
                )
                .size()
                .reset_index(name="Count")
            )

            fig = px.bar(
                college_summary,
                x="college",
                y="Count",
                color="status",
                barmode="stack",
                color_discrete_map=COLORS,
                labels={
                    "college": "College",
                    "status": "Status"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        failed = results[
            results["status"] == "FAIL"
        ]

        if not failed.empty:

            st.subheader("Exception Distribution")

            error_summary = (
                failed["error_type"]
                .value_counts()
                .rename_axis("Error Type")
                .reset_index(name="Count")
            )

            fig = px.bar(
                error_summary,
                x="Count",
                y="Error Type",
                orientation="h",
                color_discrete_sequence=[
                    "#D65C5C"
                ]
            )

            fig.update_layout(
                yaxis={
                    "categoryorder": "total ascending"
                }
            )

            fig.update_xaxes(dtick=1)

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# ==========================================
# PAGE 2: REPORT VALIDATION
# ==========================================

elif page == "Report Validation":

    show_header(
        "Report Validation",
        "Compare submitted reporting data against "
        "SQL-calculated institutional metrics."
    )

    if not database_connected:
        st.error(database_error)
        st.stop()

    st.success(
        f"{len(expected)} reference metric records calculated from SQL."
    )


    # ==========================================
    # REPORTING SCOPE SELECTION
    # ==========================================

    st.subheader("Configure Reporting Scope")

    scope_mode = st.radio(
        "Validation scope",
        [
            "Full Institutional Report",
            "Custom Reporting Scope"
        ],
        horizontal=True
    )

    scoped_expected = expected.copy()

    if scope_mode == "Custom Reporting Scope":

        s1, s2, s3 = st.columns(3)

        with s1:

            selected_colleges = st.multiselect(
                "Select Institutions",
                options=sorted(
                    expected["college"].unique()
                ),
                default=sorted(
                    expected["college"].unique()
                ),
                format_func=lambda x: COLLEGES.get(x, x)
            )

        with s2:

            selected_periods = st.multiselect(
                "Select Reporting Periods",
                options=sorted(
                    expected["reporting_period"].unique()
                ),
                default=sorted(
                    expected["reporting_period"].unique()
                )
            )

        with s3:

            selected_metrics = st.multiselect(
                "Select Metrics",
                options=sorted(
                    expected["metric"].unique()
                ),
                default=sorted(
                    expected["metric"].unique()
                )
            )

        scoped_expected = expected[
            expected["college"].isin(
                selected_colleges
            )
            & expected["reporting_period"].isin(
                selected_periods
            )
            & expected["metric"].isin(
                selected_metrics
            )
        ].copy()

    st.info(
        f"Your filters include {len(scoped_expected)} SQL reference records."
    )

    if scoped_expected.empty:

        st.warning(
            "No applicable metrics found. "
            "Please adjust your reporting scope."
        )

        st.stop()

    with st.expander("Preview SQL Reference Data"):

        st.caption("These values are calculated independently from the database. No uploaded report is needed, and previewing does not perform validation.")

        st.dataframe(
            scoped_expected,
            hide_index=True,
            use_container_width=True
        )

    st.divider()

    input_method = st.radio(
        "Select report source",
        [
            "Upload a Report",
            "Use Sample Report"
        ],
        horizontal=True
    )

    report = None
    report_name = None

    if input_method == "Upload a Report":

        uploaded_file = st.file_uploader(
            "Upload a CSV or Excel file",
            type=["csv", "xlsx"]
        )

        if uploaded_file is not None:

            try:

                report_name = uploaded_file.name

                if report_name.lower().endswith(".csv"):

                    report = pd.read_csv(
                        uploaded_file,
                        keep_default_na=False,
                        na_values=[""]
                    )

                else:

                    report = pd.read_excel(
                        uploaded_file,
                        keep_default_na=False,
                        na_values=[""]
                    )

            except Exception as error:
                st.error(f"File error: {error}")

    else:

        sample = st.selectbox(
            "Choose a sample report",
            [
                "Report with Intentional Errors",
                "Clean Reference Report"
            ]
        )

        filename = (
            "reporting_output.csv"
            if sample == "Report with Intentional Errors"
            else "reporting_clean.csv"
        )

        report_name = filename

        report = pd.read_csv(
            DATA_DIR / filename
        )

    if report is None:
        st.info("Awaiting report upload. No validation has been performed for the current selection.")

    if report is not None:

        st.caption(f"Selected report: {report_name}")

        st.write(
            f"Submitted records: **{len(report)}**"
        )

        with st.expander("Preview Report"):

            st.dataframe(
                report,
                hide_index=True,
                use_container_width=True
            )

        if st.button(
            "Run Validation",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Executing validation rules..."
                ):

                    
                    current_expected = get_expected_metrics()
                    current_report = report.copy()

                    # Check report structure before filtering.
                    required = ["college", "reporting_period", "metric", "reported_value", "unit"]
                    missing = [c for c in required if c not in current_report.columns]
                    if missing:
                        raise ValueError(f"Missing required columns: {missing}")

                    # Apply identical filters to both datasets.
                    if scope_mode == "Custom Reporting Scope":
                        def within_scope(df):
                            return df[
                                df["college"].isin(selected_colleges)
                                & df["reporting_period"].isin(selected_periods)
                                & df["metric"].isin(selected_metrics)
                            ].copy()

                        current_expected = within_scope(current_expected)
                        current_report = within_scope(current_report)

                    if current_expected.empty:
                        raise ValueError("No expected metrics found for the selected scope.")

                    results = validate_report(current_expected, current_report)

                    # Retain scope counts with the completed validation.
                    st.session_state.scope_details = {
                        "mode": scope_mode,
                        "expected": len(current_expected),
                        "submitted": len(report),
                        "included": len(current_report),
                        "excluded": len(report) - len(current_report),
                    }

                    st.session_state.results = results

                    st.session_state.report_name = (
                        report_name
                    )

                    st.session_state.validation_time = (
                        datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    )

                st.success(
                    "Validation completed successfully."
                )

            except Exception as error:
                st.error(f"Validation failed: {error}")

    if st.session_state.results is not None:

        st.divider()

        st.subheader("Latest Validation Results")

        st.caption(
            st.session_state.report_name
        )

        results = st.session_state.results

        show_summary(results)

        st.dataframe(
            results,
            hide_index=True,
            use_container_width=True
        )

        c1, c2 = st.columns(2)

        with c1:

            st.download_button(
                "Download All Results — CSV",
                data=csv_download(results),
                file_name="validation_results.csv",
                mime="text/csv"
            )

        with c2:

            st.download_button(
                "Download Excel Report",
                data=excel_download(results),
                file_name="validation_report.xlsx",
                mime=(
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                )
            )


# ==========================================
# PAGE 3: EXCEPTIONS
# ==========================================

elif page == "Exceptions":

    show_header(
        "Exception Management",
        "Investigate reporting discrepancies "
        "and prioritize corrective actions."
    )

    if st.session_state.results is None:

        st.info(
            "Run a report validation first."
        )

    else:

        failed = st.session_state.results[
            st.session_state.results["status"] == "FAIL"
        ].copy()

        if failed.empty:

            st.success(
                "No exceptions were detected."
            )

        else:

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total Exceptions",
                len(failed)
            )

            c2.metric(
                "High Severity",
                int(
                    failed["severity"]
                    .eq("High").sum()
                )
            )

            c3.metric(
                "Medium Severity",
                int(
                    failed["severity"]
                    .eq("Medium").sum()
                )
            )

            st.divider()

            st.subheader("Filter Exceptions")

            f1, f2, f3, f4 = st.columns(4)

            with f1:

                colleges = st.multiselect(
                    "College",
                    sorted(
                        failed["college"].unique()
                    )
                )

            with f2:

                periods = st.multiselect(
                    "Reporting Period",
                    sorted(
                        failed[
                            "reporting_period"
                        ].unique()
                    )
                )

            with f3:

                metrics = st.multiselect(
                    "Metric",
                    sorted(
                        failed["metric"].unique()
                    )
                )

            with f4:

                error_types = st.multiselect(
                    "Error Type",
                    sorted(
                        failed["error_type"].unique()
                    )
                )

            filtered = failed.copy()

            if colleges:

                filtered = filtered[
                    filtered["college"].isin(colleges)
                ]

            if periods:

                filtered = filtered[
                    filtered["reporting_period"]
                    .isin(periods)
                ]

            if metrics:

                filtered = filtered[
                    filtered["metric"].isin(metrics)
                ]

            if error_types:

                filtered = filtered[
                    filtered["error_type"]
                    .isin(error_types)
                ]

            st.caption(
                f"Showing {len(filtered)} of "
                f"{len(failed)} exceptions"
            )

            st.dataframe(
                filtered,
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                "Download Filtered Exceptions",
                data=csv_download(filtered),
                file_name="validation_exceptions.csv",
                mime="text/csv"
            )

            st.subheader("Exception Details")

            for _, record in filtered.iterrows():

                label = (
                    f"{record['college']} | "
                    f"{record['metric']} | "
                    f"{record['error_type']}"
                )

                with st.expander(label):

                    st.write(
                        "**Reporting Period:**",
                        record["reporting_period"]
                    )

                    st.write(
                        "**Severity:**",
                        record["severity"]
                    )

                    st.write(
                        "**Expected Value:**",
                        record["expected_value"]
                    )

                    st.write(
                        "**Reported Value:**",
                        record["reported_value"]
                    )

                    st.write(
                        "**Explanation:**",
                        record["message"]
                    )

                    st.write(
                        "**Recommended Action:** "
                        "Review the source query, "
                        "reporting definition and "
                        "submitted value."
                    )


# ==========================================
# PAGE 4: DATA DICTIONARY
# ==========================================

elif page == "Data Dictionary":

    show_header(
        "Metric Data Dictionary",
        "Definitions, calculation methods and "
        "reporting periods used by this prototype."
    )

    dictionary = pd.DataFrame([

        [
            "Enrollment Headcount",
            "Distinct enrolled students",
            "Semester",
            "Count"
        ],

        [
            "Full-Time Enrollment",
            "Distinct students with 12+ credits",
            "Semester",
            "Count"
        ],

        [
            "Part-Time Enrollment",
            "Distinct students with fewer than 12 credits",
            "Semester",
            "Count"
        ],

        [
            "Credit Hours",
            "Sum of enrolled credit hours",
            "Semester",
            "Credits"
        ],

        [
            "FTE",
            "Total credit hours divided by 15",
            "Semester",
            "FTE"
        ],

        [
            "Credentials Awarded",
            "Total degree and certificate awards",
            "Academic Year",
            "Count"
        ],

        [
            "Unique Graduates",
            "Distinct students receiving credentials",
            "Academic Year",
            "Count"
        ],

        [
            "Course Success Rate",
            "A, B and C grades divided by "
            "all registrations, including withdrawals",
            "Semester",
            "Percent"
        ],

        [
            "Retention Rate",
            "First-time fall students returning "
            "the following fall to the same college",
            "Entering Cohort",
            "Percent"
        ],

        [
            "Graduation Rate",
            "Eligible first-time fall students "
            "earning an associate degree "
            "within three academic years",
            "Entering Cohort",
            "Percent"
        ]

    ], columns=[
        "Metric",
        "Definition",
        "Reporting Period",
        "Unit"
    ])

    search = st.text_input(
        "Search for a metric"
    )

    if search:

        dictionary = dictionary[
            dictionary["Metric"].str.contains(
                search,
                case=False,
                regex=False
            )
        ]

    st.dataframe(
        dictionary,
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "These are demonstration-specific metric "
        "definitions, not official FRCC, IPEDS "
        "or SURDS reporting requirements."
    )

    st.download_button(
        "Download Data Dictionary",
        data=csv_download(dictionary),
        file_name="data_dictionary.csv",
        mime="text/csv"
    )


    st.divider()
    st.subheader("Validation Rules")
    st.caption("Ten metric-level exception types used by the validation engine. Examples below are illustrative.")

    rules = pd.DataFrame([
        ("Value Mismatch", "Reported value differs from the SQL reference beyond the comparison tolerance.", "SQL: 4000; report: 4025"),
        ("Missing Metric", "A required metric record is absent from the selected scope.", "Required enrollment headcount row is absent"),
        ("Unexpected Metric", "A submitted metric key has no corresponding SQL reference in the validation scope.", "Average Class Size in full report mode"),
        ("Duplicate Record", "The same college, reporting period and metric occur more than once.", "Two FRCC Fall 2026 headcount rows"),
        ("Negative Value", "A reported numeric value is below zero.", "Enrollment: -15"),
        ("Invalid Percentage", "A percentage exceeds 100%.", "Retention Rate: 105%"),
        ("Premature Reporting", "A numeric value is submitted when the reference value is unavailable, such as an immature cohort.", "Graduation rate of 0 for an immature cohort"),
        ("Unit Mismatch", "The reported measurement unit differs from the reference unit.", "Headcount reported as Percent instead of Count"),
        ("Missing Value", "The reported value is blank when the SQL reference has a value.", "Credit Hours left blank"),
        ("Invalid Numeric Value", "The submitted value is not a valid finite number.", "Enrollment: ABC or infinity"),
    ], columns=["Validation Rule", "What It Checks", "Example"])

    st.dataframe(rules, hide_index=True, use_container_width=True)
    st.info("Custom scope excludes unrelated records before validation. Missing required records and duplicate records within scope still generate exceptions. Full report mode also checks unexpected metric keys. A blank reference and blank submitted value may pass when the unit and key match.")
    st.caption("Separate structural checks reject invalid report formats, such as missing required columns. The engine reports one primary exception per metric key.")
    st.download_button("Download Validation Rules", data=csv_download(rules), file_name="validation_rules.csv", mime="text/csv")


# ==========================================
# PAGE 5: ABOUT PROJECT
# ==========================================

elif page == "About Project":

    show_header(
        "About DSIR Report Assurance",
        "An institutional research reporting "
        "quality assurance proof of concept."
    )

    st.subheader("Project Objective")

    st.write(
        "Reduce manual reporting reconciliation "
        "by automatically comparing institutional "
        "database metrics against submitted reports."
    )

    st.subheader("Project Architecture")

    st.code(
        """
        Synthetic Institutional Data
                    |
                    v
              SQLite Database
                    |
                    v
            SQL Metric Calculation
                    |
                    v
        Python Validation Engine <--- Submitted Report
                    |
                    v
           Streamlit Application
                    |
                    v
         Exceptions & Audit Reports
        """,
        language="text"
    )

    st.subheader("Technology Stack")

    technology = pd.DataFrame({
        "Technology": [
            "Python",
            "SQL",
            "SQLite",
            "Pandas",
            "Streamlit",
            "Plotly",
            "OpenPyXL",
            "Git"
        ],

        "Purpose": [
            "Backend and validation logic",
            "Independent metric calculation",
            "Relational database",
            "Data processing and reconciliation",
            "Interactive web interface",
            "Data visualization",
            "Excel report generation",
            "Source control"
        ]
    })

    st.dataframe(
        technology,
        hide_index=True,
        use_container_width=True
    )

    st.subheader("Potential Institutional Benefits")

    st.markdown("""
    - Reduce manual reporting reconciliation.
    - Identify data discrepancies before publication.
    - Support consistent multi-college reporting.
    - Improve reporting transparency.
    - Provide reusable validation procedures.
    - Support data quality and reporting accountability.
    """)

    st.subheader("Data Privacy and Limitations")

    st.write(
        "All institutional data used in this project "
        "is synthetic. The application is an independent "
        "prototype and is not affiliated with FRCC or CCCS."
    )

    st.write(
        "The current prototype validates supported metrics "
        "using full or custom reporting scopes. "
        "Production implementation would require "
        "approved institutional definitions, access "
        "controls, security review and audit logging."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "DSIR Report Assurance | Version 1.0.0 | "
    "SQL • Python • Streamlit"
)
