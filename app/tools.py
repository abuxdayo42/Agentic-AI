"""Local, simulated tools for office routing and escalation drafts."""

import json
import re
from pathlib import Path


_DIRECTORY_PATH = Path(__file__).resolve().parents[1] / "data" / "office_directory.json"


def _load_directory(directory_path=None):
    path = Path(directory_path) if directory_path is not None else _DIRECTORY_PATH
    with path.open("r", encoding="utf-8") as directory_file:
        return json.load(directory_file)


def get_office_route(category, directory_path=None):
    """Return the office-directory entry for category."""
    directory = _load_directory(directory_path)
    if category not in directory:
        raise ValueError("Unknown office category")
    return directory[category]


def create_escalation_ticket(summary, category, user_id=None):
    """Return a simulated escalation-draft dictionary without storing it."""
    office_entry = get_office_route(category)
    if re.search(r"\b(password|cnic)\b", summary, flags=re.IGNORECASE):
        raise ValueError("Summary contains sensitive or restricted words")

    return {
        "ticket_id": "DRAFT-0001",
        "category": category,
        "office": office_entry["office"],
        "summary": summary,
        "status": "SIMULATED_NOT_SUBMITTED",
        "note": "This is a simulated draft and no real ticket was created.",
    }
