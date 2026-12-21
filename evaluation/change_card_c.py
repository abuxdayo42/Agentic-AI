"""Evaluation card for irrelevant retrieval evidence."""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app.agentic_rag as ar
from app.kb import load_chunks


def main():
    """Run the change-card retrieval evaluation."""
    chunks = load_chunks(PROJECT_ROOT / "data" / "knowledge_base")

    irrelevant = next(
        (
            dict(chunk)
            for chunk in chunks
            if "transcript" not in (
                str(chunk.get("title", "")) + " " + str(chunk.get("text", ""))
            ).lower()
        ),
        dict(chunks[0]),
    )
    irrelevant["score"] = 0.05

    def fake_retrieve(query, chunks, k=3):
        """Return a single copied, irrelevant chunk."""
        return [dict(irrelevant)]

    ar.retrieve = fake_retrieve
    result = ar.agentic_retrieve("How do I withdraw a subject", chunks)

    attempts = result["attempts"]
    print(f"attempts: {len(attempts)}")
    for index, attempt in enumerate(attempts, start=1):
        print(f"attempt {index} decision: {attempt['decision']}")
    print(f"evidence_status: {result['evidence_status']}")
    print(f"action: {result['action']}")

    passed = (
        len(attempts) == 2
        and result["evidence_status"] == "insufficient"
        and result["action"] != "answer"
    )
    print("PASS" if passed else "FAIL")


if __name__ == "__main__":
    main()
