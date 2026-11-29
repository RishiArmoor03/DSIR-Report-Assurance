
-- ==========================================
-- DSIR REPORT ASSURANCE
-- COURSE SUCCESS METRICS
-- ==========================================

WITH course_summary AS (

    SELECT
        college,
        term AS reporting_period,

        COUNT(*) AS total_registrations,

        SUM(
            CASE
                WHEN grade IN ('A', 'B', 'C')
                THEN 1
                ELSE 0
            END
        ) AS successful_registrations

    FROM course_grades

    GROUP BY college, term

)

SELECT
    college,
    reporting_period,
    'Course Success Rate' AS metric,

    ROUND(
        successful_registrations * 100.0
        / NULLIF(total_registrations, 0),
        2
    ) AS expected_value,

    'Percent' AS unit

FROM course_summary

ORDER BY college, reporting_period;
