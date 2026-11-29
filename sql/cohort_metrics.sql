
-- ==========================================
-- DSIR REPORT ASSURANCE
-- RETENTION AND GRADUATION METRICS
-- ==========================================

WITH cohort_summary AS (

    SELECT
        college,
        cohort_term AS reporting_period,

        COUNT(DISTINCT student_id)
            AS cohort_size,

        SUM(
            CASE
                WHEN retention_eligible = 1
                THEN 1
                ELSE 0
            END
        ) AS retention_cohort,

        SUM(
            CASE
                WHEN retention_eligible = 1
                AND retained_flag = 1
                THEN 1
                ELSE 0
            END
        ) AS retained_students,

        SUM(
            CASE
                WHEN graduation_eligible = 1
                THEN 1
                ELSE 0
            END
        ) AS graduation_cohort,

        SUM(
            CASE
                WHEN graduation_eligible = 1
                AND graduated_flag = 1
                THEN 1
                ELSE 0
            END
        ) AS graduated_students

    FROM cohorts

    GROUP BY college, cohort_term

)

-- Fall-to-Fall Retention Rate

SELECT
    college,
    reporting_period,
    'Retention Rate' AS metric,

    ROUND(
        retained_students * 100.0
        / NULLIF(retention_cohort, 0),
        2
    ) AS expected_value,

    'Percent' AS unit

FROM cohort_summary

UNION ALL

-- 150% Graduation Rate

SELECT
    college,
    reporting_period,
    'Graduation Rate',

    ROUND(
        graduated_students * 100.0
        / NULLIF(graduation_cohort, 0),
        2
    ),

    'Percent'

FROM cohort_summary

ORDER BY college, reporting_period, metric;
