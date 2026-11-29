
-- ==========================================
-- DSIR REPORT ASSURANCE
-- ENROLLMENT AND FTE METRICS
-- ==========================================

WITH enrollment_summary AS (

    SELECT
        college,
        term AS reporting_period,

        COUNT(DISTINCT student_id) AS headcount,

        COUNT(DISTINCT CASE
            WHEN credit_hours >= 12
            THEN student_id
        END) AS full_time,

        COUNT(DISTINCT CASE
            WHEN credit_hours < 12
            THEN student_id
        END) AS part_time,

        SUM(credit_hours) AS total_credits,

        ROUND(
            SUM(credit_hours) / 15.0, 2
        ) AS fte

    FROM enrollment

    GROUP BY college, term

)

-- Enrollment Headcount

SELECT
    college,
    reporting_period,
    'Enrollment Headcount' AS metric,
    headcount AS expected_value,
    'Count' AS unit

FROM enrollment_summary

UNION ALL

-- Full-Time Enrollment

SELECT
    college,
    reporting_period,
    'Full-Time Enrollment',
    full_time,
    'Count'

FROM enrollment_summary

UNION ALL

-- Part-Time Enrollment

SELECT
    college,
    reporting_period,
    'Part-Time Enrollment',
    part_time,
    'Count'

FROM enrollment_summary

UNION ALL

-- Credit Hours

SELECT
    college,
    reporting_period,
    'Credit Hours',
    total_credits,
    'Credits'

FROM enrollment_summary

UNION ALL

-- Full-Time Equivalent

SELECT
    college,
    reporting_period,
    'FTE',
    fte,
    'FTE'

FROM enrollment_summary

ORDER BY college, reporting_period, metric;
