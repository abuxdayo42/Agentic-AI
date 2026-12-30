from concurrent.futures import ThreadPoolExecutor

CREDIT_HOURS_PER_COURSE = 3


def analyze_completed_courses(transcript):
    # A course is completed when the grade is not "F"
    return [
        course["name"]
        for course in transcript
        if course["grade"] != "F"
    ]


def calculate_credit_hours(course_count, hours_per_course=CREDIT_HOURS_PER_COURSE):
    # total credit hours = number of courses x credit hours per course
    return course_count * hours_per_course


def identify_failed_courses(transcript):
    return [
        course["name"]
        for course in transcript
        if course["grade"] == "F"
    ]


def analyze_transcript_in_parallel(transcript):

    # The credit hours depend on the completed-course count,
    # so the count is calculated first and sent to the function.
    completed_count = len(analyze_completed_courses(transcript))

    with ThreadPoolExecutor(max_workers=3) as executor:

        future_courses = executor.submit(
            analyze_completed_courses, transcript
        )

        future_credits = executor.submit(
            calculate_credit_hours, completed_count
        )

        future_failed = executor.submit(
            identify_failed_courses, transcript
        )

        completed_courses = future_courses.result()
        credit_hours = future_credits.result()
        failed_courses = future_failed.result()

    return {
        "completed_courses": completed_courses,
        "course_count": completed_count,
        "credit_hours": credit_hours,
        "failed_courses": failed_courses
    }


transcript = [
    {"name": "Machine Learning", "grade": "A"},
    {"name": "Database Systems", "grade": "B"},
    {"name": "Programming Fundamentals", "grade": "A"},
    {"name": "Data Structures", "grade": "B+"},
    {"name": "Operating Systems", "grade": "C"},
    {"name": "Computer Networks", "grade": "B"},
    {"name": "Advanced Algorithms", "grade": "F"},
]

result = analyze_transcript_in_parallel(transcript)

print(result)
