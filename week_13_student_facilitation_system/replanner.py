"""Replanning: when ANY task fails, build a new plan."""
from environment import get_all_courses


def find_alternatives(student, exclude=None, below_level=None):
    """Courses the student can really take instead."""
    found = []
    for code, info in get_all_courses().items():
        if code == exclude or not info["available"]:
            continue
        if code in student["completed_courses"]:
            continue
        if below_level and int(code[2]) * 100 >= below_level:
            continue
        if all(p in student["completed_courses"] for p in info["prerequisites"]):
            found.append(code)
    return found


def replan(student, course, course_id=None):
    """Old helper: alternatives when a course is unavailable."""
    if course["available"]:
        return [course_id] if course_id else [course]
    return find_alternatives(student, exclude=course_id)


def replan_after_failure(failed_task, reason, student, course_id):
    """Return a strategy, a new plan and alternative courses."""
    result = {"strategy": "", "new_plan": [], "alternatives": [], "advice": ""}

    if reason == "student_not_found":
        result["strategy"] = "escalate"
        result["new_plan"] = ["ask_student_to_confirm_id", "refer_to_registrar"]
        result["advice"] = "Check the student ID or contact the registrar."

    elif reason == "course_not_found":
        result["strategy"] = "ask_for_valid_course"
        result["new_plan"] = ["list_valid_courses", "ask_student_to_choose"]
        result["alternatives"] = find_alternatives(student) if student else []
        result["advice"] = "Choose a valid course code."

    elif reason == "already_completed":
        result["strategy"] = "suggest_next_course"
        result["new_plan"] = ["find_next_courses", "regenerate_plan"]
        result["alternatives"] = find_alternatives(student, exclude=course_id)
        result["advice"] = "You already passed this course. Pick a new one."

    elif reason == "missing_prerequisites":
        result["strategy"] = "complete_prerequisites_first"
        result["new_plan"] = ["register_missing_prerequisites",
                              "retry_target_course_next_semester"]
        result["alternatives"] = find_alternatives(student, exclude=course_id)
        retake = [c for c in student["failed_courses"]]
        result["advice"] = ("Retake first: " + ", ".join(retake)) if retake \
            else "Complete the missing prerequisites first."

    elif reason == "registration_hold":
        result["strategy"] = "escalate"
        result["new_plan"] = ["contact_registrar_to_clear_hold",
                              "retry_after_hold_removed"]
        result["advice"] = "No course can be registered until the hold is cleared."

    elif reason == "low_cgpa":
        result["strategy"] = "lower_level_course"
        result["new_plan"] = ["find_courses_below_400_level", "regenerate_plan"]
        result["alternatives"] = find_alternatives(
            student, exclude=course_id, below_level=400)
        result["advice"] = "Raise CGPA, or take a lower-level course first."

    elif reason == "course_unavailable":
        result["strategy"] = "alternative_course"
        result["new_plan"] = ["find_alternative_courses", "regenerate_plan"]
        result["alternatives"] = find_alternatives(student, exclude=course_id)
        result["advice"] = "Take an alternative course this semester."

    else:
        result["strategy"] = "escalate"
        result["new_plan"] = ["refer_to_advisor"]
        result["advice"] = "Unknown problem. Refer to an advisor."

    return result
