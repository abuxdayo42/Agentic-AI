"""Demonstrate consent, isolation, validation, and forgetting."""

import os
import sys
import tempfile


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.memory import MemoryStore


def main():
    """Run the memory store demonstration."""
    with tempfile.TemporaryDirectory() as temp_dir:
        store = MemoryStore(os.path.join(temp_dir, "memory.db"))

        print("(1) remember style with consent=False")
        try:
            store.remember("a", "style", "concise", consent=False)
        except PermissionError as error:
            print(error)

        print("(2) remember style='concise' with consent=True")
        store.remember("a", "style", "concise", consent=True)

        print("(3) preferences for user 'a'")
        print(store.preferences("a"))

        print("(4) preferences for user 'b'")
        print(store.preferences("b"))

        print("(5) try key 'password'")
        try:
            store.remember("a", "password", "secret", consent=True)
        except ValueError as error:
            print(error)

        print("(6) forget user 'a'")
        print(store.forget("a"))

        print("(7) preferences for user 'a' again")
        print(store.preferences("a"))


if __name__ == "__main__":
    main()
