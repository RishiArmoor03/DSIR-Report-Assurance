
# Testing and Quality Assurance

## 1. Testing Strategy

The application uses four verification approaches:

- Synthetic source data verification.
- SQL reference metric reconciliation.
- Automated Python testing.
- Manual application testing.

## 2. Verification Results

| Verification Process | Passed | Failed |
|---|---:|---:|
| Synthetic source data checks | 40 | 0 |
| SQL metric reconciliation | 228 | 0 |
| Original automated tests | 16 | 0 |
| Custom scope automated tests | 6 | 0 |

Total automated Pytest tests: 22 passed.

## 3. Automated Testing Files

tests/test_validation.py

Covers database reference availability,
clean and incorrect reports, error detection,
invalid values, and report structure.

tests/test_reporting_scope.py

Covers custom scope filtering, excluded records,
single metric validation, missing metrics,
and multi-college reconciliation.

Scope tests reproduce the filtering logic
implemented in app.py and exercise the
validation engine.

The Streamlit interface is tested manually.

## 4. Execute Automated Tests

```bash
python -m pytest tests/ -v
```

Expected result:

22 passed

## 5. Manual Validation Scenarios

| Scenario | Passed | Failed |
|---|---:|---:|
| Full clean report | 228 | 0 |
| Full incorrect report | 221 | 8 |
| FRCC Fall 2026 enrollment, clean | 5 | 0 |
| FRCC Fall 2026 enrollment, incorrect | 4 | 1 |
| FRCC Fall 2026 FTE | 1 | 0 |
| FRCC Fall 2026 headcount, incorrect | 0 | 1 |
| All colleges, Fall 2026 headcount | 1 | 2 |
| Missing LCC 2025-26 credentials | 0 | 1 |

## 6. Intentional Reporting Errors

The sample incorrect report contains eight
intentional discrepancies:

1. FRCC enrollment headcount value mismatch.
2. FRCC retention rate value mismatch.
3. LCC missing credentials metric.
4. LCC duplicate enrollment headcount.
5. OC part-time enrollment value mismatch.
6. OC premature graduation reporting.
7. FRCC unexpected metric.
8. OC invalid course success percentage.

## 7. Custom Scope Demonstration

Report:
reporting_output.csv

Institution:
FRCC

Reporting Period:
Fall 2026

Selected Metrics:

- Enrollment Headcount
- Full-Time Enrollment
- Part-Time Enrollment
- Credit Hours
- FTE

Expected Results:

- Submitted records: 229
- Records within scope: 5
- Excluded records: 224
- Passed: 4
- Failed: 1
- Pass rate: 80%

## 8. Manual Interface Checklist

- Database connection.
- Sidebar navigation.
- CSV uploads.
- Excel uploads.
- Built-in sample reports.
- Full report validation.
- Custom reporting scope.
- SQL reference preview.
- Validation dashboard.
- Interactive charts.
- Exception filtering.
- CSV downloads.
- Excel downloads.
- Data dictionary search.
- Validation rules documentation.
- Session state persistence.

## 9. Testing Limitations

Passing tests demonstrates agreement with
the implemented prototype requirements.

It does not establish:

- Production readiness.
- Official reporting compliance.
- Enterprise security certification.
- Complete application test coverage.
- Accuracy of real institutional source data.

Production implementation would require
additional integration, security, performance,
and user acceptance testing.
