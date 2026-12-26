"""Loads the JSON data and gives simple functions to read it."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


def _load(filename):
    with open(DATA_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


def get_student_record(student_id):
    return _load("students.json").get(student_id)


def get_course_record(course_id):
    return _load("courses.json").get(course_id)


def get_registration_policy():
    return _load("policies.json")


def get_all_courses():
    return _load("courses.json")