"""Replanning: find other courses when the first choice cannot be used."""
from environment import get_all_courses


def replan(student, course, course_id=None):
    if course["available"]:
        return [course_id] if course_id else [course]

    print("Original plan is invalid.")
    print("Replanning...")

    alternatives = []
    for code, info in get_all_courses().items():
        if code == course_id or not info["available"]:
            continue
        if code in student["completed_courses"]:
            continue
        if all(p in student["completed_courses"] for p in info["prerequisites"]):
            alternatives.append(code)

    print("Alternative courses:", alternatives)
    return alternatives
