
-- ==========================================
-- DSIR REPORT ASSURANCE
-- CREDENTIAL AND GRADUATE METRICS
-- ==========================================

WITH reporting_periods AS (

    SELECT DISTINCT
        college,
        academic_year

    FROM enrollment

),

credential_summary AS (

    SELECT
        p.college,
        p.academic_year AS reporting_period,

        COUNT(c.credential_id)
            AS credentials_awarded,

        COUNT(DISTINCT c.student_id)
            AS unique_graduates

    FROM reporting_periods p

    LEFT JOIN credentials c
        ON p.college = c.college
        AND p.academic_year = c.academic_year

    GROUP BY
        p.college,
        p.academic_year

)

-- Total Credentials Awarded

SELECT
    college,
    reporting_period,
    'Credentials Awarded' AS metric,
    credentials_awarded AS expected_value,
    'Count' AS unit

FROM credential_summary

UNION ALL

-- Unduplicated Graduates

SELECT
    college,
    reporting_period,
    'Unique Graduates',
    unique_graduates,
    'Count'

FROM credential_summary

ORDER BY college, reporting_period, metric;
