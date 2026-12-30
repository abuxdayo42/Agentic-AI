import re

# Degree plans: the required courses for each program (sample data).
DEGREE_PLANS = {
    "BSCS": [
        "Programming Fundamentals",
        "Data Structures",
        "Database Systems",
        "Operating Systems",
        "Computer Networks",
        "Software Engineering",
        "Artificial Intelligence",
    ],
    "MSCS": [
        "Machine Learning",
        "Database Systems",
        "Advanced Algorithms",
        "Software Architecture",
        "Research Methods",
    ],
}

# Completed courses per student (sample data).
TRANSCRIPTS = {
    "BSCS-001": [
        "Programming Fundamentals",
        "Data Structures",
        "Database Systems",
    ],
    "BSCS-011": [
        "Programming Fundamentals",
        "Data Structures",
    ],
    "MSCS-001": [
        "Machine Learning",
        "Database Systems",
    ],
}


def identify_student(student_id):
    # Normalize "BSCS 011", "bscs_011" and "BSCS-011" to "BSCS-011"
    parts = re.split(r"[-\s_]+", student_id.strip().upper())
    program = parts[0]

    if program not in DEGREE_PLANS:
        raise ValueError(
            f"Unknown program '{program}'. "
            f"Supported: {', '.join(DEGREE_PLANS)}"
        )

    return {
        "student_id": "-".join(parts),
        "program": program
    }


def analyze_transcript(student):
    return {
        "student": student,
        "completed_courses": TRANSCRIPTS.get(
            student["student_id"], []
        )
    }


def identify_outstanding_courses(academic_record):
    program = academic_record["student"]["program"]
    completed = academic_record["completed_courses"]

    # Required courses of this program that are not completed yet
    return [
        course
        for course in DEGREE_PLANS[program]
        if course not in completed
    ]


def generate_recommendations(outstanding_courses):
    return outstanding_courses[:2]


def run_sequential_workflow(student_id):

    student = identify_student(student_id)

    academic_record = analyze_transcript(student)

    outstanding = identify_outstanding_courses(
        academic_record
    )

    recommendations = generate_recommendations(
        outstanding
    )

    return {
        "student": student,
        "completed": academic_record["completed_courses"],
        "outstanding": outstanding,
        "recommendations": recommendations
    }


if __name__ == "__main__":
    student_id = "BSCS-011"   # change the ID here

    try:
        result = run_sequential_workflow(student_id)
        print(result)
    except ValueError as exc:
        print("Error:", exc)
