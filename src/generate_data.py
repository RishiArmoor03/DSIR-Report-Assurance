import pandas as pd
import random
from pathlib import Path

# Ensure reproducible results
random.seed(42)

# Define project data folder
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# Define colleges and synthetic student populations
colleges = {
    "FRCC": 5000,
    "LCC": 800,
    "OC": 700
}

students = []
student_id = 100001

# Generate synthetic student records
for college, population in colleges.items():

    for _ in range(population):

        students.append({
            "student_id": student_id,
            "college": college,
            "age": random.randint(17, 60),
            "gender": random.choice([
                "Male", "Female", "Not Reported"
            ]),
            "race_ethnicity": random.choice([
                "White",
                "Hispanic or Latino",
                "Black or African American",
                "Asian",
                "Other",
                "Not Reported"
            ]),
            "first_generation": random.choice([
                "Yes", "No"
            ]),
            "pell_eligible": random.choice([
                "Yes", "No"
            ])
        })

        student_id += 1

# Convert records into a DataFrame
students_df = pd.DataFrame(students)

# Export to CSV
students_df.to_csv(
    DATA_DIR / "students.csv",
    index=False
)

# Display summary
print("Student dataset generated successfully!")
print(f"Total students: {len(students_df)}")
print("\nStudents by college:")
print(students_df["college"].value_counts())



# ==========================================
# GENERATE SEMESTER ENROLLMENT DATA
# ==========================================

terms = [
    ("Fall 2023", "2023-24"),
    ("Spring 2024", "2023-24"),
    ("Summer 2024", "2023-24"),
    ("Fall 2024", "2024-25"),
    ("Spring 2025", "2024-25"),
    ("Summer 2025", "2024-25"),
    ("Fall 2025", "2025-26"),
    ("Spring 2026", "2025-26"),
    ("Summer 2026", "2025-26"),
    ("Fall 2026", "2026-27")
]

programs = [
    "Associate of Arts",
    "Associate of Science",
    "Business Administration",
    "Computer Science",
    "Nursing",
    "Cybersecurity",
    "Accounting",
    "Automotive Technology",
    "General Studies",
    "Early Childhood Education"
]

enrollment = []

for student in students:

    program = random.choice(programs)

    # Assign a starting semester
    start_term = random.choice([
        0, 1, 3, 4, 6, 7, 9
    ])

    previously_enrolled = False
    last_regular_term = None

    for term_index in range(start_term, len(terms)):

        term, academic_year = terms[term_index]

        # Lower enrollment probability in summer
        if "Summer" in term:
            probability = 0.25
        else:
            probability = 0.78

        # Guarantee enrollment in the starting term
        if term_index != start_term:
            if random.random() > probability:
                continue

        # Generate enrolled credit hours
        if "Summer" in term:
            credit_hours = random.randint(1, 9)
        else:
            credit_hours = random.randint(3, 18)

        # Determine enrollment status
        status = (
            "Full-Time"
            if credit_hours >= 12
            else "Part-Time"
        )

        # Determine student type
        if not previously_enrolled:
            student_type = "First-Time"
        elif last_regular_term is not None:
            if term_index - last_regular_term > 2:
                student_type = "Returning"
            else:
                student_type = "Continuing"
        else:
            student_type = "Continuing"

        enrollment.append({
            "student_id": student["student_id"],
            "college": student["college"],
            "term": term,
            "academic_year": academic_year,
            "credit_hours": credit_hours,
            "enrollment_status": status,
            "student_type": student_type,
            "program": program,
            "instruction_mode": random.choice([
                "Online",
                "In-Person",
                "Hybrid"
            ])
        })

        previously_enrolled = True

        if "Summer" not in term:
            last_regular_term = term_index

# Convert records into a DataFrame
enrollment_df = pd.DataFrame(enrollment)

# Export enrollment dataset
enrollment_df.to_csv(
    DATA_DIR / "enrollment.csv",
    index=False
)

# Display summary
print("\nEnrollment dataset generated successfully!")
print(f"Total enrollment records: {len(enrollment_df)}")

print("\nEnrollment by term:")
print(enrollment_df.groupby("term")["student_id"].nunique())

print("\nEnrollment by status:")
print(enrollment_df["enrollment_status"].value_counts())



# ==========================================
# GENERATE COURSE AND GRADE DATA
# ==========================================

courses = [
    ("ENG101", "English Composition"),
    ("MAT101", "College Mathematics"),
    ("BIO101", "General Biology"),
    ("CIS101", "Introduction to Computers"),
    ("CSC101", "Introduction to Programming"),
    ("BUS101", "Introduction to Business"),
    ("PSY101", "General Psychology"),
    ("SOC101", "Introduction to Sociology"),
    ("HIS101", "United States History"),
    ("COM101", "Public Speaking"),
    ("ACC101", "Financial Accounting"),
    ("CNG101", "Networking Fundamentals")
]

grade_options = ["A", "B", "C", "D", "F", "W"]

grade_weights = [
    0.30,
    0.30,
    0.20,
    0.07,
    0.08,
    0.05
]

course_grades = []
registration_id = 1

for record in enrollment:

    remaining_credits = record["credit_hours"]

    # Select courses without duplicates
    selected_courses = random.sample(
        courses, len(courses)
    )

    for course_code, course_name in selected_courses:

        if remaining_credits == 0:
            break

        # Allocate up to 3 credits per course
        course_credits = min(3, remaining_credits)

        # Generate a final grade
        grade = random.choices(
            grade_options,
            weights=grade_weights,
            k=1
        )[0]

        # Determine successful completion
        success_flag = (
            1 if grade in ["A", "B", "C"] else 0
        )

        course_grades.append({
            "registration_id": registration_id,
            "student_id": record["student_id"],
            "college": record["college"],
            "term": record["term"],
            "course_code": course_code,
            "course_name": course_name,
            "credit_hours": course_credits,
            "grade": grade,
            "success_flag": success_flag
        })

        registration_id += 1
        remaining_credits -= course_credits

# Convert records into a DataFrame
course_grades_df = pd.DataFrame(course_grades)

# Export course registration records
course_grades_df.to_csv(
    DATA_DIR / "course_grades.csv",
    index=False
)

# Display summary
print("\nCourse grade dataset generated successfully!")

print(
    f"Total course registrations: "
    f"{len(course_grades_df)}"
)

print("\nGrade distribution:")
print(course_grades_df["grade"].value_counts())

success_rate = (
    course_grades_df["success_flag"].mean() * 100
)

print(
    f"\nOverall course success rate: "
    f"{success_rate:.2f}%"
)

print("\nTotal enrollment credit hours:")
print(enrollment_df["credit_hours"].sum())

print("\nTotal registered course credit hours:")
print(course_grades_df["credit_hours"].sum())

# Validate credit hour consistency
assert (
    enrollment_df["credit_hours"].sum()
    == course_grades_df["credit_hours"].sum()
), "Credit hour mismatch detected!"

print("\nCredit hour validation: PASSED")



# ==========================================
# GENERATE CREDENTIAL COMPLETION DATA
# ==========================================

credentials = []
credential_id = 1

# Calculate successfully earned credits
successful_courses = course_grades_df[
    course_grades_df["success_flag"] == 1
]

earned_by_term = (
    successful_courses
    .groupby(["student_id", "term"])["credit_hours"]
    .sum()
    .to_dict()
)

# Define degree types based on academic program
degree_types = {
    "Associate of Arts": "AA",
    "Associate of Science": "AS",
    "General Studies": "AA"
}

# Establish chronological term order
term_order = {
    term[0]: index
    for index, term in enumerate(terms)
}

# Organize enrollment records chronologically
sorted_enrollment = enrollment_df.copy()

sorted_enrollment["term_order"] = (
    sorted_enrollment["term"].map(term_order)
)

sorted_enrollment = sorted_enrollment.sort_values(
    ["student_id", "term_order"]
)

# Generate credential awards
for student_id, records in sorted_enrollment.groupby(
    "student_id"
):

    cumulative_credits = 0
    certificate_awarded = False
    degree_awarded = False

    for _, record in records.iterrows():

        term = record["term"]
        program = record["program"]

        earned_credits = earned_by_term.get(
            (student_id, term), 0
        )

        cumulative_credits += earned_credits

        # Award eligible certificates
        if (
            cumulative_credits >= 12
            and not certificate_awarded
            and random.random() < 0.15
        ):

            credentials.append({
                "credential_id": credential_id,
                "student_id": student_id,
                "college": record["college"],
                "credential_type": "Certificate",
                "program": program,
                "award_term": term,
                "academic_year": record["academic_year"],
                "earned_credits": cumulative_credits
            })

            credential_id += 1
            certificate_awarded = True

        # Award eligible associate degrees
        if (
            cumulative_credits >= 60
            and not degree_awarded
            and random.random() < 0.65
        ):

            credential_type = degree_types.get(
                program, "AAS"
            )

            credentials.append({
                "credential_id": credential_id,
                "student_id": student_id,
                "college": record["college"],
                "credential_type": credential_type,
                "program": program,
                "award_term": term,
                "academic_year": record["academic_year"],
                "earned_credits": cumulative_credits
            })

            credential_id += 1
            degree_awarded = True

# Convert records into a DataFrame
credentials_df = pd.DataFrame(credentials)

# Export credential dataset
credentials_df.to_csv(
    DATA_DIR / "credentials.csv",
    index=False
)

# Display summary
print("\nCredential dataset generated successfully!")

print(
    f"Total credentials awarded: "
    f"{len(credentials_df)}"
)

print(
    f"Unique graduates: "
    f"{credentials_df['student_id'].nunique()}"
)

print("\nCredentials by type:")
print(
    credentials_df["credential_type"].value_counts()
)

print("\nCredentials by academic year:")
print(
    credentials_df.groupby("academic_year")
    ["credential_id"].count()
)

print("\nCredentials by college:")
print(
    credentials_df["college"].value_counts()
)

# Validate credential eligibility
degree_records = credentials_df[
    credentials_df["credential_type"] != "Certificate"
]

certificate_records = credentials_df[
    credentials_df["credential_type"] == "Certificate"
]

assert (
    degree_records["earned_credits"] >= 60
).all(), "Invalid degree award detected!"

assert (
    certificate_records["earned_credits"] >= 12
).all(), "Invalid certificate award detected!"

assert credentials_df[
    "credential_id"
].is_unique, "Duplicate credential ID detected!"

print("\nCredential eligibility validation: PASSED")
print("Credential ID uniqueness validation: PASSED")




# ==========================================
# GENERATE RETENTION AND GRADUATION COHORTS
# ==========================================

cohorts = []

# Latest available term in our dataset
latest_term = "Fall 2026"
latest_term_index = term_order[latest_term]

# Select first-time fall students
first_time_students = enrollment_df[
    (enrollment_df["student_type"] == "First-Time")
    & (enrollment_df["term"].str.startswith("Fall"))
]

# Create enrollment lookup for fast comparisons
enrollment_lookup = set(
    zip(
        enrollment_df["student_id"],
        enrollment_df["college"],
        enrollment_df["term"]
    )
)

# Select associate degree awards
degree_awards = credentials_df[
    credentials_df["credential_type"].isin(
        ["AA", "AS", "AAS"]
    )
]

degree_lookup = (
    degree_awards
    .groupby(["student_id", "college"])["award_term"]
    .apply(list)
    .to_dict()
)

# Generate cohort records
for _, record in first_time_students.iterrows():

    student_id = record["student_id"]
    college = record["college"]
    cohort_term = record["term"]

    cohort_year = int(cohort_term.split()[1])

    retention_term = f"Fall {cohort_year + 1}"

    graduation_deadline = (
        f"Summer {cohort_year + 3}"
    )

    # Check retention observation eligibility
    retention_eligible = int(
        retention_term in term_order
        and term_order[retention_term]
        <= latest_term_index
    )

    retained_flag = None

    if retention_eligible:

        retained_flag = int(
            (
                student_id,
                college,
                retention_term
            ) in enrollment_lookup
        )

    # Check graduation observation eligibility
    graduation_eligible = int(
        graduation_deadline in term_order
        and term_order[graduation_deadline]
        <= latest_term_index
    )

    graduated_flag = None

    if graduation_eligible:

        student_awards = degree_lookup.get(
            (student_id, college), []
        )

        graduated_flag = int(
            any(
                term_order[cohort_term]
                <= term_order[award_term]
                <= term_order[graduation_deadline]
                for award_term in student_awards
            )
        )

    cohorts.append({
        "student_id": student_id,
        "college": college,
        "cohort_term": cohort_term,
        "entry_status": record["enrollment_status"],
        "program": record["program"],
        "retention_term": retention_term,
        "retention_eligible": retention_eligible,
        "retained_flag": retained_flag,
        "graduation_deadline": graduation_deadline,
        "graduation_eligible": graduation_eligible,
        "graduated_flag": graduated_flag
    })

# Convert records into a DataFrame
cohorts_df = pd.DataFrame(cohorts)

# Preserve nullable integer values
cohorts_df["retained_flag"] = (
    cohorts_df["retained_flag"].astype("Int64")
)

cohorts_df["graduated_flag"] = (
    cohorts_df["graduated_flag"].astype("Int64")
)

# Export cohort dataset
cohorts_df.to_csv(
    DATA_DIR / "cohorts.csv",
    index=False
)

# Display cohort summary
print("\nCohort dataset generated successfully!")
print(f"Total cohort records: {len(cohorts_df)}")

print("\nCohort sizes:")
print(
    cohorts_df.groupby("cohort_term")
    ["student_id"].nunique()
)

# Calculate retention rates
retention_data = cohorts_df[
    cohorts_df["retention_eligible"] == 1
]

retention_summary = retention_data.groupby(
    ["college", "cohort_term"]
).agg(
    cohort_size=("student_id", "nunique"),
    retained_students=("retained_flag", "sum")
)

retention_summary["retention_rate"] = (
    retention_summary["retained_students"]
    / retention_summary["cohort_size"]
    * 100
).round(2)

print("\nFall-to-fall retention summary:")
print(retention_summary.to_string())

# Calculate graduation rates
graduation_data = cohorts_df[
    cohorts_df["graduation_eligible"] == 1
]

graduation_summary = graduation_data.groupby(
    ["college", "cohort_term"]
).agg(
    cohort_size=("student_id", "nunique"),
    graduated_students=("graduated_flag", "sum")
)

graduation_summary["graduation_rate"] = (
    graduation_summary["graduated_students"]
    / graduation_summary["cohort_size"]
    * 100
).round(2)

print("\n150% graduation summary:")
print(graduation_summary.to_string())

# ==========================================
# COHORT DATA VALIDATION
# ==========================================

assert not cohorts_df.duplicated(
    ["student_id", "college", "cohort_term"]
).any(), "Duplicate cohort records detected!"

assert cohorts_df.loc[
    cohorts_df["retention_eligible"] == 0,
    "retained_flag"
].isna().all(), "Invalid retention observation!"

assert cohorts_df.loc[
    cohorts_df["graduation_eligible"] == 0,
    "graduated_flag"
].isna().all(), "Invalid graduation observation!"

assert cohorts_df.loc[
    cohorts_df["retention_eligible"] == 1,
    "retained_flag"
].isin([0, 1]).all(), "Invalid retention flag!"

assert cohorts_df.loc[
    cohorts_df["graduation_eligible"] == 1,
    "graduated_flag"
].isin([0, 1]).all(), "Invalid graduation flag!"

print("\nCohort uniqueness validation: PASSED")
print("Retention observation validation: PASSED")
print("Graduation observation validation: PASSED")





# ==========================================
# GENERATE SIMULATED REPORTING OUTPUT
# ==========================================

reporting_records = []


def add_metric(college, period, metric, value, unit):

    reporting_records.append({
        "college": college,
        "reporting_period": period,
        "metric": metric,
        "reported_value": value,
        "unit": unit
    })


# Generate enrollment-related metrics
for (college, term), records in enrollment_df.groupby(
    ["college", "term"]
):

    headcount = records["student_id"].nunique()

    full_time = records.loc[
        records["enrollment_status"] == "Full-Time",
        "student_id"
    ].nunique()

    part_time = records.loc[
        records["enrollment_status"] == "Part-Time",
        "student_id"
    ].nunique()

    credit_hours = records["credit_hours"].sum()

    add_metric(
        college, term,
        "Enrollment Headcount",
        headcount, "Count"
    )

    add_metric(
        college, term,
        "Full-Time Enrollment",
        full_time, "Count"
    )

    add_metric(
        college, term,
        "Part-Time Enrollment",
        part_time, "Count"
    )

    add_metric(
        college, term,
        "Credit Hours",
        credit_hours, "Credits"
    )

    add_metric(
        college, term,
        "FTE",
        round(credit_hours / 15, 2),
        "FTE"
    )


# Generate credential-related metrics
for college in colleges:

    for academic_year in sorted(
        enrollment_df["academic_year"].unique()
    ):

        records = credentials_df[
            (credentials_df["college"] == college)
            & (
                credentials_df["academic_year"]
                == academic_year
            )
        ]

        add_metric(
            college, academic_year,
            "Credentials Awarded",
            len(records), "Count"
        )

        add_metric(
            college, academic_year,
            "Unique Graduates",
            records["student_id"].nunique(),
            "Count"
        )


# Generate course success rates
for (college, term), records in course_grades_df.groupby(
    ["college", "term"]
):

    success_rate = round(
        records["success_flag"].mean() * 100,
        2
    )

    add_metric(
        college, term,
        "Course Success Rate",
        success_rate, "Percent"
    )


# Generate retention and graduation metrics
for (college, cohort_term), records in cohorts_df.groupby(
    ["college", "cohort_term"]
):

    retention_records = records[
        records["retention_eligible"] == 1
    ]

    graduation_records = records[
        records["graduation_eligible"] == 1
    ]

    retention_rate = (
        round(
            retention_records["retained_flag"].mean()
            * 100, 2
        )
        if not retention_records.empty
        else None
    )

    graduation_rate = (
        round(
            graduation_records["graduated_flag"].mean()
            * 100, 2
        )
        if not graduation_records.empty
        else None
    )

    add_metric(
        college, cohort_term,
        "Retention Rate",
        retention_rate, "Percent"
    )

    add_metric(
        college, cohort_term,
        "Graduation Rate",
        graduation_rate, "Percent"
    )


# Convert records into a DataFrame
reporting_df = pd.DataFrame(reporting_records)

# Save an unmodified reference report
reporting_df.to_csv(
    DATA_DIR / "reporting_clean.csv",
    index=False
)

# ==========================================
# INTRODUCE INTENTIONAL REPORTING ERRORS
# ==========================================

# Error 1: Inflated enrollment headcount
mask = (
    (reporting_df["college"] == "FRCC")
    & (reporting_df["reporting_period"] == "Fall 2026")
    & (reporting_df["metric"] == "Enrollment Headcount")
)

reporting_df.loc[mask, "reported_value"] += 25


# Error 2: Incorrect retention rate
mask = (
    (reporting_df["college"] == "FRCC")
    & (reporting_df["reporting_period"] == "Fall 2025")
    & (reporting_df["metric"] == "Retention Rate")
)

reporting_df.loc[mask, "reported_value"] += 5


# Error 3: Missing credentials metric
mask = (
    (reporting_df["college"] == "LCC")
    & (reporting_df["reporting_period"] == "2025-26")
    & (reporting_df["metric"] == "Credentials Awarded")
)

reporting_df = reporting_df.loc[~mask].copy()


# Error 4: Duplicate enrollment record
duplicate_record = reporting_df[
    (reporting_df["college"] == "LCC")
    & (reporting_df["reporting_period"] == "Fall 2026")
    & (reporting_df["metric"] == "Enrollment Headcount")
].copy()

reporting_df = pd.concat(
    [reporting_df, duplicate_record],
    ignore_index=True
)


# Error 5: Negative enrollment count
mask = (
    (reporting_df["college"] == "OC")
    & (reporting_df["reporting_period"] == "Fall 2026")
    & (reporting_df["metric"] == "Part-Time Enrollment")
)

reporting_df.loc[mask, "reported_value"] = -15


# Error 6: Premature graduation reporting
mask = (
    (reporting_df["college"] == "OC")
    & (reporting_df["reporting_period"] == "Fall 2026")
    & (reporting_df["metric"] == "Graduation Rate")
)

reporting_df.loc[mask, "reported_value"] = 0


# Error 7: Unexpected metric
unexpected_metric = pd.DataFrame([{
    "college": "FRCC",
    "reporting_period": "Fall 2026",
    "metric": "Unrecognized Student Count",
    "reported_value": 125,
    "unit": "Count"
}])

reporting_df = pd.concat(
    [reporting_df, unexpected_metric],
    ignore_index=True
)


# Error 8: Invalid percentage
mask = (
    (reporting_df["college"] == "OC")
    & (reporting_df["reporting_period"] == "Fall 2025")
    & (reporting_df["metric"] == "Course Success Rate")
)

reporting_df.loc[mask, "reported_value"] = 105


# Export report containing intentional errors
reporting_df.to_csv(
    DATA_DIR / "reporting_output.csv",
    index=False
)

# Display summary
print("\nReporting datasets generated successfully!")

print(
    f"Clean reporting records: "
    f"{len(reporting_records)}"
)

print(
    f"Reporting records with errors: "
    f"{len(reporting_df)}"
)

print("Intentional error scenarios: 8")

print("\nReporting metrics:")
print(reporting_df["metric"].value_counts())

print("\nReporting records by college:")
print(reporting_df["college"].value_counts())

print("\nFiles created:")
print(" - reporting_clean.csv")
print(" - reporting_output.csv")
