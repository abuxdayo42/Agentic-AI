"""Registration agent: connects environment, planner and replanner."""
from environment import get_student_record, get_course_record, get_registration_policy
from planner import create_plan
from replanner import replan


def registration_agent(student_id, course_id, show_plan=True):
    student = get_student_record(student_id)
    course = get_course_record(course_id)
    policy = get_registration_policy()

    if not student:
        return "Student record not found."
    if not course:
        return "Course not found."

    if show_plan:
        print("\nPLANNING WORKFLOW")
        for task in create_plan():
            print("Executing:", task)

    if course_id in student["completed_courses"]:
        return "Not eligible. Course already completed."

    missing = [c for c in course["prerequisites"]
               if c not in student["completed_courses"]]
    if missing:
        return f"Not eligible. Missing prerequisites: {missing}"

    if student["registration_hold"]:
        return "Registration blocked due to an administrative hold."

    min_cgpa = policy["min_cgpa_for_400_level"]
    if course_id.startswith("CS4") and student["cgpa"] < min_cgpa:
        return f"Not eligible. CGPA {student['cgpa']} is below the minimum {min_cgpa} for 400-level courses."

    if not course["available"]:
        alternatives = replan(student, course, course_id)
        return f"Course unavailable. Alternatives: {alternatives}"

    return "Student is eligible for registration."


TEST_CASES = [
    ("S101", "CS401", "Student is eligible for registration."),
    ("S102", "CS401", "Not eligible. Missing prerequisites: ['CS301']"),
    ("S103", "CS401", "Registration blocked due to an administrative hold."),
    ("S101", "CS402", "Course unavailable. Alternatives: ['CS302', 'CS401']"),
    ("S104", "CS401", "Not eligible. CGPA 1.8 is below the minimum 2.0 for 400-level courses."),
    ("S105", "CS201", "Student is eligible for registration."),
    ("S101", "CS101", "Not eligible. Course already completed."),
    ("S999", "CS401", "Student record not found."),
    ("S101", "CS999", "Course not found."),
]


def run_tests():
    passed = 0
    print("\nTEST RESULTS")
    print("-" * 70)
    for student_id, course_id, expected in TEST_CASES:
        actual = registration_agent(student_id, course_id, show_plan=False)
        ok = actual == expected
        passed += ok
        print(f"{student_id} {course_id}: {'PASS' if ok else 'FAIL'}")
        if not ok:
            print("  expected:", expected)
            print("  actual:  ", actual)
    print("-" * 70)
    print(f"{passed}/{len(TEST_CASES)} tests passed")


if __name__ == "__main__":
    result = registration_agent("S101", "CS401")
    print("\nFINAL RESULT:")
    print(result)
    run_tests()
