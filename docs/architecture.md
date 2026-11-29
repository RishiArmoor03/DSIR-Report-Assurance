
# System Architecture

## 1. Overview

DSIR Report Assurance uses a modular architecture
that separates data storage, metric calculation,
validation logic, and user interaction.

This separation improves maintainability,
reusability, and reporting transparency.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Synthetic Data Generator] --> B[Source CSV Files]
    B --> C[SQLite Database]
    C --> D[SQL Calculation Layer]
    D --> E[SQL Reference Metrics]
    F[Uploaded CSV or Excel Report] --> G[Scope Filtering]
    E --> G
    G --> H[Python Validation Engine]
    H --> I[Validation Results]
    I --> J[Streamlit Dashboard]
    I --> K[Exception Management]
    I --> L[CSV and Excel Exports]
```

## 3. Application Layers

### Data Layer

Stores synthetic institutional records in a
relational SQLite database.

Source tables:

- students
- enrollment
- course_grades
- credentials
- cohorts

The database contains 125,427 source records.

### SQL Calculation Layer

Calculates 228 reference metric records using
four dedicated SQL query files:

- enrollment_metrics.sql
- credential_metrics.sql
- course_metrics.sql
- cohort_metrics.sql

Each reference record contains:

- college
- reporting_period
- metric
- expected_value
- unit

### Database Service Layer

File: src/database_service.py

Responsibilities:

- Establish read-only database connections.
- Execute institutional SQL queries.
- Retrieve calculated reference metrics.
- Combine results into a Pandas DataFrame.

### Validation Layer

File: src/validation_engine.py

Responsibilities:

- Verify required report columns.
- Check reporting keys.
- Identify duplicate records.
- Reconcile expected and reported metrics.
- Apply ten metric-level validation rules.
- Classify records as PASS or FAIL.
- Generate exception descriptions.

### Presentation Layer

File: app.py

Responsibilities:

- CSV and Excel report uploads.
- Reporting scope selection.
- SQL reference data previews.
- Interactive dashboards.
- Exception filtering.
- Result downloads.
- Session-based validation history.

## 4. Reporting Keys

The following fields form the composite
reporting key:

- college
- reporting_period
- metric

This key identifies an institutional metric
for a specific college and reporting period.

## 5. Reporting Scope

Full validation compares the submitted report
against the complete SQL reference dataset.

Custom validation applies identical filters
to the SQL reference data and submitted report.

Records outside the selected scope are excluded.

Missing required records within the selected
scope remain validation exceptions.

## 6. Data Flow

1. Generate synthetic source records.
2. Import source records into SQLite.
3. Execute SQL metric queries.
4. Select reporting scope.
5. Upload the submitted report.
6. Filter both datasets when using custom scope.
7. Execute the validation engine.
8. Display validation results.
9. Investigate exceptions.
10. Export results.

## 7. Security and Data Governance

The prototype uses synthetic institutional data
and read-only database connections.

Production implementation would require:

- Institutional data access authorization.
- Single sign-on.
- Role-based access controls.
- Secure infrastructure.
- Permanent audit logging.
- Approved metric definitions.
- Institutional security and privacy reviews.

## 8. Production Integration Concept

An institutional implementation could connect
to an authorized enterprise data warehouse
instead of the synthetic SQLite database.

Approved SQL queries could calculate reference
metrics for comparison against Power BI,
Excel, and other institutional reporting outputs.

The validation engine could be reused with
appropriate changes to database connectivity,
metric definitions, and reporting governance.

This architecture is illustrative and does
not represent the verified internal architecture
of any participating institution.
