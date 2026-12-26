"""Registration agent: execute the plan, and replan when a task fails."""
from environment import (
    get_student_record, get_course_record, get_registration_policy,
)
from planner import create_plan, backward_plan
from dependency_graph import build_graph
from replanner import replan_after_failure
import networkx as nx

MAX_REPLAN_DEPTH = 1


# ---------------- the 9 task functions ----------------
# Each returns (ok, reason). reason is None when ok.

def identify_student(ctx):
    ctx["student"] = get_student_record(ctx["student_id"])
    return (ctx["student"] is not None, "student_not_found")


def retrieve_transcript(ctx):
    ctx["transcript"] = ctx["student"]
    return True, None


def retrieve_course(ctx):
    ctx["course"] = get_course_record(ctx["course_id"])
    return (ctx["course"] is not None, "course_not_found")


def retrieve_policy(ctx):
    ctx["policy"] = get_registration_policy()
    return True, None


def check_prerequisites(ctx):
    done = ctx["student"]["completed_courses"]
    if ctx["course_id"] in done:
        return False, "already_completed"
    ctx["missing"] = [c for c in ctx["course"]["prerequisites"] if c not in done]
    return (not ctx["missing"], "missing_prerequisites")


def check_restrictions(ctx):
    if ctx["student"]["registration_hold"]:
        return False, "registration_hold"
    minimum = ctx["policy"]["min_cgpa_for_400_level"]
    if ctx["course_id"].startswith("CS4") and ctx["student"]["cgpa"] < minimum:
        return False, "low_cgpa"
    return True, None


def check_availability(ctx):
    return (ctx["course"]["available"], "course_unavailable")


def determine_eligibility(ctx):
    ctx["eligible"] = True
    return True, None


def generate_response(ctx):
    ctx["message"] = "Student is eligible for registration."
    return True, None


TASK_FUNCTIONS = {
    "identify_student": identify_student,
    "retrieve_transcript": retrieve_transcript,
    "retrieve_course": retrieve_course,
    "retrieve_policy": retrieve_policy,
    "check_prerequisites": check_prerequisites,
    "check_restrictions": check_restrictions,
    "check_availability": check_availability,
    "determine_eligibility": determine_eligibility,
    "generate_response": generate_response,
}


def plan_is_valid(plan):
    """A plan is valid if every dependency comes before its task."""
    graph = build_graph()
    position = {task: i for i, task in enumerate(plan)}
    return all(position[a] < position[b] for a, b in graph.edges) \
        and nx.is_directed_acyclic_graph(graph)


def failure_message(ctx, reason, alternatives):
    c = ctx.get("course_id")
    if reason == "student_not_found":
        return "Student record not found."
    if reason == "course_not_found":
        return "Course not found."
    if reason == "already_completed":
        return "Not eligible. Course already completed."
    if reason == "missing_prerequisites":
        return f"Not eligible. Missing prerequisites: {ctx['missing']}"
    if reason == "registration_hold":
        return "Registration blocked due to an administrative hold."
    if reason == "low_cgpa":
        minimum = ctx["policy"]["min_cgpa_for_400_level"]
        return (f"Not eligible. CGPA {ctx['student']['cgpa']} is below the "
                f"minimum {minimum} for 400-level courses.")
    if reason == "course_unavailable":
        return f"Course unavailable. Alternatives: {alternatives}"
    return f"Failed at {reason}."


def run_workflow(student_id, course_id, plan=None, depth=0, verbose=True):
    """Run the plan. If a task fails, replan. Returns a result dictionary."""
    plan = plan or create_plan()
    if not plan_is_valid(plan):
        raise ValueError("Plan breaks a dependency")

    ctx = {"student_id": student_id, "course_id": course_id}
    if verbose:
        print("\nPLANNING WORKFLOW")

    for task in plan:
        ok, reason = TASK_FUNCTIONS[task](ctx)
        if verbose:
            print(f"Executing: {task} -> {'ok' if ok else 'FAILED (' + reason + ')'}")
        if ok:
            continue

        # ---- a task failed: REPLAN ----
        advice = replan_after_failure(task, reason, ctx.get("student"), course_id)
        alternatives = []
        if depth < MAX_REPLAN_DEPTH:
            for alt in advice["alternatives"]:
                new_plan = backward_plan("response", verbose=False)  # regenerate
                sub = run_workflow(student_id, alt, new_plan, depth + 1, False)
                if sub["status"] == "eligible":
                    alternatives.append(alt)
        if verbose:
            print("\nREPLANNING")
            print("Failed task:", task, "| reason:", reason)
            print("Strategy:", advice["strategy"])
            print("New plan:", advice["new_plan"])
            print("Eligible alternatives:", alternatives)
            print("Advice:", advice["advice"])
        return {
            "status": "not_eligible",
            "message": failure_message(ctx, reason, alternatives),
            "failed_task": task, "reason": reason,
            "strategy": advice["strategy"], "new_plan": advice["new_plan"],
            "alternatives": alternatives, "advice": advice["advice"],
        }

    return {"status": "eligible", "message": ctx["message"],
            "failed_task": None, "reason": None, "strategy": None,
            "new_plan": [], "alternatives": [], "advice": ""}


def registration_agent(student_id, course_id, show_plan=True):
    return run_workflow(student_id, course_id, verbose=show_plan)["message"]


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


def demo_replanning():
    print("\n" + "=" * 70)
    print("REPLANNING DEMOS (a different task fails each time)")
    print("=" * 70)
    for sid, cid in [("S102", "CS401"), ("S104", "CS401"), ("S101", "CS402"),
                     ("S103", "CS401")]:
        print(f"\n### {sid} wants {cid}")
        run_workflow(sid, cid)


if __name__ == "__main__":
    print("MAIN WORKFLOW: S101 wants CS401")
    result = run_workflow("S101", "CS401")
    print("\nFINAL RESULT:")
    print(result["message"])
    run_tests()
    demo_replanning()
