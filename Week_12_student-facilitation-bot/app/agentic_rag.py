"""Bounded agentic retrieval controller."""

import logging
import re

from app.kb import retrieve

# Minimum retrieval score considered sufficient evidence.
EVIDENCE_THRESHOLD = 0.3

SYNONYMS = {
    "drop": "withdraw",
    "fail": "repeat",
    "failed": "repeat",
    "letter": "transcript",
    "deficiency": "prerequisite",
    "subject": "course",
}


def _rewrite_query(query):
    """Expand the query with configured synonyms."""
    def replace(match):
        word = match.group(0)
        replacement = SYNONYMS.get(word.lower())
        if replacement:
            return f"{word} {replacement}"
        return word

    return re.sub(r"[A-Za-z]+", replace, query)


def _is_vague(query):
    """Return whether a query is too short or lacks a specific intent."""
    words = re.findall(r"[a-z0-9]+", query.lower())
    vague_words = {
        "help", "issue", "problem", "question", "something", "stuff",
        "thing", "fix", "it",
    }
    if len(words) <= 2:
        return True
    return len(set(words).intersection(vague_words)) > 0 and len(words) <= 6


def agentic_retrieve(query, chunks, max_attempts=2):
    """Retrieve evidence within a bounded retry budget and choose a safe action."""
    attempt_limit = min(2, max(1, int(max_attempts)))
    plan = [
        "retrieve the original query",
        "rewrite with synonyms when evidence is insufficient",
        "stop at the attempt limit and choose a safe action",
    ]
    attempts = []
    current_query = query
    retrieved_chunks = []

    for attempt_number in range(1, attempt_limit + 1):
        retrieved_chunks = retrieve(current_query, chunks)
        top_ids = [
            item.get("chunk_id", item.get("id"))
            for item in retrieved_chunks
        ]
        scores = [float(item.get("score", 0.0)) for item in retrieved_chunks]
        top_score = scores[0] if scores else 0.0
        sufficient = top_score >= EVIDENCE_THRESHOLD

        if sufficient:
            decision = "sufficient"
        elif attempt_number < attempt_limit:
            decision = "rewrite"
        else:
            decision = "insufficient"

        attempts.append({
            "query": current_query,
            "top_ids": top_ids,
            "scores": scores,
            "decision": decision,
        })
        logging.info(
            "agentic retrieval attempt %d query=%r top_score=%.3f decision=%s",
            attempt_number,
            current_query,
            top_score,
            decision,
        )

        if sufficient:
            return {
                "plan": plan,
                "attempts": attempts,
                "chunks": retrieved_chunks,
                "evidence_status": "sufficient",
                "action": "answer",
            }

        if attempt_number >= attempt_limit:
            break

        rewritten_query = _rewrite_query(current_query)
        if rewritten_query.lower() == current_query.lower():
            attempts[-1]["decision"] = "no useful rewrite"
            logging.info("no useful rewrite for query=%r", current_query)
            break
        current_query = rewritten_query

    evidence_status = "insufficient"
    action = "clarify" if _is_vague(query) else "escalate"
    logging.info("agentic retrieval final evidence_status=%s action=%s", evidence_status, action)
    return {
        "plan": plan,
        "attempts": attempts,
        "chunks": retrieved_chunks,
        "evidence_status": evidence_status,
        "action": action,
    }
