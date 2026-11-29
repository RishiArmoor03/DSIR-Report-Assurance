
-- ==========================================
-- DSIR REPORT ASSURANCE
-- DATABASE SCHEMA
-- ==========================================

CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY,
    college TEXT NOT NULL
        CHECK (college IN ('FRCC', 'LCC', 'OC')),
    age INTEGER NOT NULL CHECK (age >= 0),
    gender TEXT NOT NULL,
    race_ethnicity TEXT NOT NULL,
    first_generation TEXT NOT NULL,
    pell_eligible TEXT NOT NULL,
    UNIQUE (student_id, college)
);


CREATE TABLE IF NOT EXISTS enrollment (
    student_id INTEGER NOT NULL,
    college TEXT NOT NULL,
    term TEXT NOT NULL,
    academic_year TEXT NOT NULL,
    credit_hours INTEGER NOT NULL
        CHECK (credit_hours > 0),
    enrollment_status TEXT NOT NULL
        CHECK (enrollment_status IN (
            'Full-Time', 'Part-Time'
        )),
    student_type TEXT NOT NULL,
    program TEXT NOT NULL,
    instruction_mode TEXT NOT NULL,

    PRIMARY KEY (student_id, college, term),

    FOREIGN KEY (student_id, college)
        REFERENCES students(student_id, college)
);


CREATE TABLE IF NOT EXISTS course_grades (
    registration_id INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL,
    college TEXT NOT NULL,
    term TEXT NOT NULL,
    course_code TEXT NOT NULL,
    course_name TEXT NOT NULL,
    credit_hours INTEGER NOT NULL
        CHECK (credit_hours > 0),
    grade TEXT NOT NULL
        CHECK (grade IN ('A','B','C','D','F','W')),
    success_flag INTEGER NOT NULL
        CHECK (success_flag IN (0, 1)),

    FOREIGN KEY (student_id, college, term)
        REFERENCES enrollment(
            student_id, college, term
        )
);


CREATE TABLE IF NOT EXISTS credentials (
    credential_id INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL,
    college TEXT NOT NULL,
    credential_type TEXT NOT NULL
        CHECK (credential_type IN (
            'AA', 'AS', 'AAS', 'Certificate'
        )),
    program TEXT NOT NULL,
    award_term TEXT NOT NULL,
    academic_year TEXT NOT NULL,
    earned_credits INTEGER NOT NULL
        CHECK (earned_credits >= 0),

    FOREIGN KEY (student_id, college)
        REFERENCES students(student_id, college)
);


CREATE TABLE IF NOT EXISTS cohorts (
    student_id INTEGER NOT NULL,
    college TEXT NOT NULL,
    cohort_term TEXT NOT NULL,
    entry_status TEXT NOT NULL,
    program TEXT NOT NULL,
    retention_term TEXT NOT NULL,
    retention_eligible INTEGER NOT NULL
        CHECK (retention_eligible IN (0, 1)),
    retained_flag INTEGER
        CHECK (retained_flag IN (0, 1)),
    graduation_deadline TEXT NOT NULL,
    graduation_eligible INTEGER NOT NULL
        CHECK (graduation_eligible IN (0, 1)),
    graduated_flag INTEGER
        CHECK (graduated_flag IN (0, 1)),

    PRIMARY KEY (
        student_id, college, cohort_term
    ),

    FOREIGN KEY (student_id, college)
        REFERENCES students(student_id, college)
);


-- Indexes for efficient reporting queries

CREATE INDEX IF NOT EXISTS idx_enrollment_term
ON enrollment(college, term);

CREATE INDEX IF NOT EXISTS idx_grades_term
ON course_grades(college, term);

CREATE INDEX IF NOT EXISTS idx_credentials_year
ON credentials(college, academic_year);

CREATE INDEX IF NOT EXISTS idx_cohorts_term
ON cohorts(college, cohort_term);



