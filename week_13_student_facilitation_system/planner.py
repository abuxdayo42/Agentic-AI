"""Goal decomposition and the two planning styles."""

PLAN_DESCRIPTIONS = {
    "identify_student": "Identify the student",
    "retrieve_transcript": "Retrieve the academic record",
    "retrieve_course": "Retrieve course information",
    "retrieve_policy": "Retrieve the registration policy",
    "check_prerequisites": "Check prerequisites",
    "check_restrictions": "Check registration restrictions",
    "check_availability": "Check course availability",
    "determine_eligibility": "Determine eligibility",
    "generate_response": "Generate the recommendation",
}


def create_plan():
    return list(PLAN_DESCRIPTIONS)


def forward_planning(student, course):
    print("Current state:", student)
    print("Step 1: Retrieve transcript")
    print("Step 2: Retrieve course prerequisites")
    print("Step 3: Check prerequisite completion")
    print("Step 4: Check registration restrictions")
    print("Step 5: Determine eligibility")


def backward_planning(student, course):
    return ["prerequisites_completed", "no_registration_hold", "course_available"]


if __name__ == "__main__":
    for number, task in enumerate(create_plan(), start=1):
        print(f"{number}. {task}: {PLAN_DESCRIPTIONS[task]}")
