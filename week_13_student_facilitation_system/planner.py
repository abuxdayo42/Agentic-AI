"""Goal decomposition, forward planning and backward planning."""

# Each task NEEDS some facts and GIVES one fact.
TASKS = {
    "identify_student": {
        "needs": [], "gives": "student_known",
        "desc": "Identify the student"},
    "retrieve_transcript": {
        "needs": ["student_known"], "gives": "transcript",
        "desc": "Retrieve the academic record"},
    "retrieve_course": {
        "needs": [], "gives": "course_info",
        "desc": "Retrieve course information"},
    "retrieve_policy": {
        "needs": [], "gives": "policy",
        "desc": "Retrieve the registration policy"},
    "check_prerequisites": {
        "needs": ["transcript", "course_info"], "gives": "prereq_result",
        "desc": "Check prerequisites"},
    "check_restrictions": {
        "needs": ["transcript", "policy"], "gives": "restriction_result",
        "desc": "Check registration restrictions"},
    "check_availability": {
        "needs": ["course_info"], "gives": "availability_result",
        "desc": "Check course availability"},
    "determine_eligibility": {
        "needs": ["prereq_result", "restriction_result", "availability_result"],
        "gives": "eligibility",
        "desc": "Determine eligibility"},
    "generate_response": {
        "needs": ["eligibility"], "gives": "response",
        "desc": "Generate the recommendation"},
}

PLAN_DESCRIPTIONS = {name: t["desc"] for name, t in TASKS.items()}
PRODUCER = {t["gives"]: name for name, t in TASKS.items()}


def create_plan():
    """Goal decomposition: the 9 subtasks, in a safe order."""
    return list(TASKS)


def forward_planning(student, course):
    """Start from what we know now and move toward the goal."""
    print("Current state: student", student["name"], "wants", course["name"])
    known = set()
    plan = []
    for number, task in enumerate(create_plan(), start=1):
        missing = [f for f in TASKS[task]["needs"] if f not in known]
        if missing:
            print(f"Step {number}: {task} BLOCKED, missing facts: {missing}")
            continue
        known.add(TASKS[task]["gives"])
        plan.append(task)
        print(f"Step {number}: {task} -> now known: {TASKS[task]['gives']}")
    return plan


def backward_plan(goal="response", verbose=True):
    """Start from the goal fact and work back to what must happen first."""
    plan = []

    def regress(fact, depth):
        task = PRODUCER[fact]
        if verbose:
            print("  " * depth + f"goal '{fact}' needs task '{task}'")
        for needed in TASKS[task]["needs"]:
            if PRODUCER[needed] not in plan:
                regress(needed, depth + 1)
        if task not in plan:
            plan.append(task)

    regress(goal, 0)
    return plan


def backward_planning(student, course):
    """Goal first: list the conditions that must be true, then plan back."""
    conditions = {
        "prerequisites_completed": all(
            p in student["completed_courses"] for p in course["prerequisites"]),
        "no_registration_hold": not student["registration_hold"],
        "course_available": course["available"],
    }
    print("GOAL: student is eligible for the course")
    for name, value in conditions.items():
        print(f"  required condition {name}: {'TRUE' if value else 'FALSE'}")
    print("Working backward from the goal:")
    plan = backward_plan("response")
    print("Execution order found:", plan)
    return {"conditions": conditions, "plan": plan}


if __name__ == "__main__":
    from environment import get_student_record, get_course_record
    s = get_student_record("S101")
    c = get_course_record("CS401")

    print("=== 9 SUBTASKS ===")
    for number, task in enumerate(create_plan(), start=1):
        print(f"{number}. {task}: {PLAN_DESCRIPTIONS[task]}")

    print("\n=== FORWARD PLANNING ===")
    forward_planning(s, c)

    print("\n=== BACKWARD PLANNING (goal: full response) ===")
    backward_planning(s, c)

    print("\n=== BACKWARD PLANNING (smaller goal: only 'is the course available?') ===")
    small = backward_plan("availability_result")
    print("Only these tasks are needed:", small)
