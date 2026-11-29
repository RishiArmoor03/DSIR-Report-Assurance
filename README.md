
# DSIR Report Assurance

### Institutional Research and Reporting Quality Assurance

![Python](https://img.shields.io/badge/Python-3.12-blue)
![SQL](https://img.shields.io/badge/Database-SQLite-blue)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![Tests](https://img.shields.io/badge/Tests-22%20Passed-brightgreen)
![Data](https://img.shields.io/badge/Data-Synthetic-orange)
![Version](https://img.shields.io/badge/Version-1.0.0-blue)

## Project Overview

DSIR Report Assurance is an independent institutional
research and data quality assurance prototype designed
to automate the validation of institutional reports
against independently calculated SQL reference metrics.

The application demonstrates how SQL, Python, automated
testing, and interactive data visualization can support
accurate, consistent, and reproducible institutional
reporting in a multi-college environment.

## Business Problem

Institutional research departments regularly produce
and verify reports supporting:

- Enrollment monitoring
- Institutional effectiveness
- Student success and retention
- Graduation and completion
- Executive decision-making
- Accreditation and compliance reporting
- Business intelligence dashboards
- Ad hoc institutional data requests

Manually reconciling reporting outputs against
institutional databases can be time-consuming,
repetitive, and susceptible to human error.

This project demonstrates an automated approach
to identifying reporting discrepancies before
information is distributed to stakeholders.

## Proposed Solution

The application independently calculates reference
metrics using SQL and compares them against
submitted CSV or Excel reports.

Analysts can configure the validation scope by
institution, reporting period, and metric.

The application automatically detects discrepancies,
generates exception reports, and provides an
interactive interface for investigating results.

## Demonstration Institutions

The prototype models a multi-college reporting
environment involving:

- Front Range Community College (FRCC)
- Lamar Community College (LCC)
- Otero College (OC)

All data is synthetic. No actual institutional
records or confidential student information are used.

## Key Features

- Independent SQL-based metric calculations
- Read-only relational database access
- CSV and Excel report uploads
- Full institutional report validation
- Custom reporting scope selection
- Automated exception detection
- Interactive validation dashboard
- College-level reporting comparisons
- Exception filtering and investigation
- CSV and Excel result exports
- Searchable metric data dictionary
- Documented validation rules
- Automated regression testing

## Supported Institutional Metrics

| Metric | Reporting Period | Unit |
|---|---|---|
| Enrollment Headcount | Semester | Count |
| Full-Time Enrollment | Semester | Count |
| Part-Time Enrollment | Semester | Count |
| Credit Hours | Semester | Credits |
| Full-Time Equivalent (FTE) | Semester | FTE |
| Credentials Awarded | Academic Year | Count |
| Unique Graduates | Academic Year | Count |
| Course Success Rate | Semester | Percent |
| Retention Rate | Entering Cohort | Percent |
| Graduation Rate | Entering Cohort | Percent |

Metric definitions are demonstration-specific and
are not intended to represent official institutional
or regulatory reporting requirements.

## Validation Rules

The validation engine supports ten metric-level
exception types.

| Rule | Description |
|---|---|
| Value Mismatch | Reported value differs from SQL reference |
| Missing Metric | Required metric record is absent |
| Unexpected Metric | No corresponding reference metric exists |
| Duplicate Record | The same metric key appears multiple times |
| Negative Value | Reported numerical value is below zero |
| Invalid Percentage | Reported percentage exceeds 100% |
| Premature Reporting | Value reported when reference is unavailable |
| Unit Mismatch | Incorrect measurement unit |
| Missing Value | Required numerical value is blank |
| Invalid Numeric Value | Reported value is not a valid finite number |

Structural validation also checks required columns
and reporting keys.

## Reporting Scope

The application supports two validation modes.

### Full Institutional Report

Validates the entire submitted report against
all 228 predefined SQL reference records.

### Custom Reporting Scope

Allows analysts to select specific institutions,
reporting periods, and supported metrics.

Identical filters are applied to both SQL reference
data and submitted reporting data.

Records outside the selected scope are excluded
rather than classified as validation failures.

Required records missing within the selected
scope are still reported as exceptions.

## System Architecture

```mermaid
flowchart TD
    A[Synthetic Institutional Data] --> B[SQLite Database]
    B --> C[SQL Metric Calculation]
    C --> D[Reporting Scope Filter]
    E[CSV or Excel Report] --> F[Reporting Scope Filter]
    D --> G[Python Validation Engine]
    F --> G
    G --> H[Streamlit Application]
    H --> I[Validation Dashboard]
    H --> J[Exception Management]
    H --> K[CSV and Excel Exports]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and validation logic |
| SQL | Institutional metric calculations |
| SQLite | Relational data storage |
| Pandas | Data transformation and reconciliation |
| Streamlit | Interactive web application |
| Plotly | Interactive data visualizations |
| OpenPyXL | Excel report generation |
| Pytest | Automated testing |
| Git | Source control |
| GitHub | Project repository and collaboration |

## Synthetic Dataset

The relational database contains 125,427
synthetically generated source records.

| Dataset | Records |
|---|---:|
| Students | 6,500 |
| Enrollment | 24,442 |
| Course Grades | 88,455 |
| Credentials | 2,382 |
| Cohorts | 3,648 |
| Total | 125,427 |

The SQL calculation layer generates 228
reference metric records across ten supported
metrics and three institutions.

## Application Pages

### Overview

Displays validation performance, pass rates,
exception counts, college-level comparisons,
and exception distribution.

### Report Validation

Supports report uploads, sample reports,
reporting scope configuration, SQL reference
previews, and validation result exports.

### Exceptions

Supports filtering and investigating individual
reporting discrepancies.

### Data Dictionary

Provides metric definitions, measurement units,
reporting periods, and validation rules.

### About Project

Documents the project objective, architecture,
technology stack, benefits, and limitations.

## Demonstration Results

| Scenario | Passed | Failed |
|---|---:|---:|
| Complete clean report | 228 | 0 |
| Complete report with intentional errors | 221 | 8 |
| FRCC clean enrollment scope | 5 | 0 |
| FRCC incorrect enrollment scope | 4 | 1 |
| Single correct metric | 1 | 0 |
| Missing metric within scope | 0 | 1 |

The complete incorrect report contains eight
intentionally introduced discrepancies.

Additional custom scope scenarios demonstrate
that the validation engine can reconcile targeted
reports without producing unrelated exceptions.

## Quality Assurance

| Verification Process | Result |
|---|---|
| Synthetic data verification | 40/40 passed |
| SQL metric verification | 228/228 passed |
| Original automated tests | 16/16 passed |
| Custom reporting scope tests | 6/6 passed |
| Total automated Pytest tests | 22/22 passed |
| Manual application testing | Completed |

The tests cover metric reconciliation, invalid
values, duplicate records, missing metrics,
report structure, and custom reporting scope.

Scope tests reproduce the filtering logic and
exercise the validation engine. Streamlit
interface behavior was tested manually.

## Project Structure

```text
DSIR-Report-Assurance/
|
|-- .streamlit/
|   |-- config.toml
|
|-- data/
|   |-- Synthetic source datasets
|   |-- Sample reporting files
|   |-- Verification outputs
|
|-- database/
|   |-- dsir.db
|
|-- sql/
|   |-- schema.sql
|   |-- enrollment_metrics.sql
|   |-- credential_metrics.sql
|   |-- course_metrics.sql
|   |-- cohort_metrics.sql
|
|-- src/
|   |-- generate_data.py
|   |-- verify_data.py
|   |-- create_database.py
|   |-- calculate_metrics.py
|   |-- verify_sql_metrics.py
|   |-- database_service.py
|   |-- validation_engine.py
|   |-- run_validation.py
|
|-- tests/
|   |-- test_validation.py
|   |-- test_reporting_scope.py
|
|-- docs/
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore
```

## Installation and Execution

### 1. Download the repository

Download or clone this repository from GitHub
and open the project folder.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

### 4. Install project dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Build the database if required

```bash
python src/create_database.py
```

### 6. Launch the application

```bash
python -m streamlit run app.py
```

### 7. Run automated tests

```bash
python -m pytest tests/ -v
```

## How to Use

1. Open the Report Validation page.
2. Select full or custom reporting scope.
3. Choose institutions, periods, and metrics.
4. Preview the SQL reference data.
5. Upload a CSV or Excel report.
6. Run validation.
7. Review the Overview dashboard.
8. Investigate discrepancies in Exceptions.
9. Download validation results.

Built-in sample reports are available for
demonstration without preparing a separate file.

## Potential Institutional Benefits

- Reduce repetitive manual reconciliation.
- Identify reporting discrepancies before release.
- Improve consistency across institutions.
- Support Power BI report quality assurance.
- Improve transparency of reporting definitions.
- Support recurring and ad hoc data requests.
- Establish reusable validation procedures.
- Improve reporting reproducibility.

## Limitations and Future Enhancements

This project is a functional proof of concept,
not a production institutional reporting system.

Potential future enhancements include:

- Authorized institutional data warehouse integration
- Power BI and enterprise reporting integration
- Institutionally approved metric definitions
- Additional reporting metrics
- Centralized metric registry
- Configurable validation tolerances
- Flexible input column mapping
- Single sign-on and role-based access controls
- Permanent validation history and audit logs
- Automated report scheduling
- Exception resolution and approval workflows
- Continuous integration and automated deployment

## Data Privacy and Disclaimer

All student, enrollment, course, credential,
and cohort records used in this project are
synthetically generated.

This project is an independent portfolio
demonstration and is not affiliated with,
endorsed by, or commissioned by FRCC,
Lamar Community College, Otero College,
or the Colorado Community College System.

The application validates agreement with its
reference calculations. It does not certify
official reporting compliance or guarantee
the accuracy of underlying source data.

Only synthetic or appropriately authorized
non-confidential reports should be uploaded.

## Author

**Rishi Vardhan Reddy Armoor**

Institutional Effectiveness Specialist |
Institutional Research |
Data Analytics |
Business Intelligence

Developed as an independent portfolio project
demonstrating institutional reporting automation,
SQL-based reconciliation, Python development,
data quality assurance, and process improvement.
