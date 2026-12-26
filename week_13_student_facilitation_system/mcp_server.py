"""MCP server: exposes university data as tools, a resource and a prompt."""
import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("UniversityServices")
BASE = Path(__file__).parent / "data"


def load_data(filename):
    with open(BASE / filename, encoding="utf-8") as f:
        return json.load(f)


@mcp.tool()
def get_student(student_id: str) -> str:
    """Retrieve a student academic record."""
    return json.dumps(load_data("students.json").get(student_id, {"error": "Student not found"}))


@mcp.tool()
def get_course(course_id: str) -> str:
    """Retrieve course information."""
    return json.dumps(load_data("courses.json").get(course_id, {"error": "Course not found"}))


@mcp.tool()
def check_prerequisites(student_id: str, course_id: str) -> str:
    """Check whether a student completed course prerequisites."""
    student = load_data("students.json").get(student_id)
    course = load_data("courses.json").get(course_id)
    if not student or not course:
        return json.dumps({"error": "Student or course not found"})
    missing = [c for c in course["prerequisites"]
               if c not in student["completed_courses"]]
    return json.dumps({"passed": len(missing) == 0, "missing_courses": missing})


@mcp.tool()
def check_restrictions(student_id: str) -> str:
    """Check whether a student has a registration hold."""
    student = load_data("students.json").get(student_id)
    if not student:
        return json.dumps({"error": "Student not found"})
    return json.dumps({"passed": not student["registration_hold"],
                       "registration_hold": student["registration_hold"]})


@mcp.tool()
def check_availability(course_id: str) -> str:
    """Check whether a course is available this semester."""
    course = load_data("courses.json").get(course_id)
    if not course:
        return json.dumps({"error": "Course not found"})
    return json.dumps({"passed": course["available"]})


@mcp.resource("university://policies/registration")
def registration_policy() -> str:
    """Registration policy information."""
    return json.dumps(load_data("policies.json"))


@mcp.prompt()
def analyze_registration(student_id: str, course_id: str) -> str:
    """Reusable template for analyzing registration eligibility."""
    return (
        f"Analyze registration eligibility for student {student_id} "
        f"and course {course_id}. Check prerequisites, restrictions, "
        "course availability, and applicable registration policy. "
        "Explain the evidence and identify any unresolved checks."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
