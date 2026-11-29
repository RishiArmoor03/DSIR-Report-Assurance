
# Institutional Metric Definitions

## Purpose

This document describes the demonstration-specific
metric calculations implemented in DSIR Report Assurance.

These definitions are not official IPEDS, SURDS,
HLC, or institutional reporting definitions.

## 1. Enrollment Headcount

Definition:
Unduplicated count of enrolled students
within a college and reporting term.

Calculation:
COUNT(DISTINCT student_id)

Unit: Count

Reporting period: Semester

## 2. Full-Time Enrollment

Definition:
Unduplicated count of enrolled students
with at least 12 enrolled credit hours.

Unit: Count

Reporting period: Semester

## 3. Part-Time Enrollment

Definition:
Unduplicated count of enrolled students
with fewer than 12 enrolled credit hours.

Unit: Count

Reporting period: Semester

## 4. Credit Hours

Definition:
Total enrolled student credit hours.

Calculation:
SUM(credit_hours)

Unit: Credits

Reporting period: Semester

## 5. Full-Time Equivalent (FTE)

Definition:
Simplified semester enrollment workload
expressed as full-time equivalents.

Calculation:
Total enrolled credit hours / 15

Unit: FTE

Reporting period: Semester

Limitation:
Actual institutional FTE definitions may use
different credit-hour denominators and
reporting conventions.

## 6. Credentials Awarded

Definition:
Total number of degree and certificate awards
within the reporting academic year.

Calculation:
Count of credential award records.

Unit: Count

Reporting period: Academic Year

## 7. Unique Graduates

Definition:
Unduplicated count of students receiving
one or more credentials within the academic year.

Calculation:
COUNT(DISTINCT student_id)

Unit: Count

Reporting period: Academic Year

## 8. Course Success Rate

Definition:
Percentage of course registrations resulting
in an A, B, or C grade.

Calculation:
Successful course registrations /
Total course registrations * 100

Withdrawals are included in the denominator.

Unit: Percent

Reporting period: Semester

## 9. Retention Rate

Definition:
Percentage of eligible first-time fall students
returning to the same college the following fall.

Calculation:
Retained students /
Eligible cohort students * 100

Unit: Percent

Reporting period: Entering Cohort

Incomplete observation periods are represented
by null reference values.

## 10. Graduation Rate

Definition:
Percentage of eligible first-time fall students
earning an associate degree within three
academic years.

Calculation:
Graduated students /
Eligible cohort students * 100

Unit: Percent

Reporting period: Entering Cohort

Incomplete observation periods are represented
by null reference values.

Retention and graduation calculations aggregate
eligibility and outcome flags stored in the
synthetic cohort table.

They do not independently reconstruct cohorts
from raw enrollment and credential records.

## Reporting Coverage

| Metric Category | Reference Records |
|---|---:|
| Enrollment and FTE | 150 |
| Credentials | 24 |
| Course Success | 30 |
| Retention and Graduation | 24 |
| Total | 228 |

The 2026-27 academic year contains partial
academic-year data.

## Methodological Limitations

Production reporting would require approved
definitions covering:

- Census dates.
- Cohort inclusion and exclusion criteria.
- Transfer student treatment.
- Institutional reporting calendars.
- Credential classification.
- Reporting precision and rounding.
- Regulatory reporting requirements.
- Historical data revisions.
