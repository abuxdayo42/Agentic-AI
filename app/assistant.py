"""Offline facilitation assistant orchestration."""

import re

from app.agents import route_intent
from app.agentic_rag import EVIDENCE_THRESHOLD, agentic_retrieve
from app.kb import load_chunks
from app.memory import MemoryStore
from app.tools import create_escalation_ticket, get_office_route


class FacilitationAssistant:
    """Coordinate routing, retrieval, escalation, and short-lived memory."""

    def __init__(self, kb_dir, db_path):
        """Load knowledge chunks and initialize memory."""
        self.chunks = load_chunks(kb_dir)
        self.memory = MemoryStore(db_path)

    @staticmethod
    def _first_sentence(text):
        """Return the first sentence from chunk text."""
        cleaned = re.sub(r"\s+", " ", str(text).strip())
        if not cleaned:
            return ""
        match = re.search(r"^(.+?[.!?])(?:\s|$)", cleaned)
        return match.group(1).strip() if match else cleaned

    @staticmethod
    def _safe_response(answer):
        """Build a safe escalation response for failures."""
        return {
            "answer": answer,
            "citations": [],
            "evidence_status": "insufficient",
            "action": "escalate",
            "state": "CLOSED",
            "trace": ["route_intent", "safe_escalation", "CLOSED"],
            "next_steps": ["A human office should review this request."],
            "escalation_required": True,
        }

    def answer(self, message, user_id="anonymous"):
        """Answer a message or route it to a safe clarification/escalation."""
        try:
            route = route_intent(message)
            category = route.get("intent", "general")

            if route.get("action") == "escalate":
                office_entry = get_office_route(category)
                ticket = create_escalation_ticket(message, category, user_id)
                response = {
                    "answer": (
                        "This request requires human review. "
                        f"{office_entry['office']} must confirm the appropriate next step."
                    ),
                    "citations": [],
                    "evidence_status": "insufficient",
                    "action": "escalate",
                    "state": "CLOSED",
                    "trace": ["route_intent", "create_escalation_ticket", "CLOSED"],
                    "next_steps": [f"Contact {office_entry['office']} for human confirmation."],
                    "escalation_required": True,
                }
                self.memory.add_episode(
                    user_id,
                    f"Escalated request for category {category}; no real ticket was created.",
                )
                return response

            if route.get("action") == "clarify":
                response = {
                    "answer": "Could you provide a little more detail about the university service you need?",
                    "citations": [],
                    "evidence_status": "insufficient",
                    "action": "clarify",
                    "state": "CLOSED",
                    "trace": ["route_intent", "clarify", "CLOSED"],
                    "next_steps": ["Provide the service or topic and any relevant course or process name."],
                    "escalation_required": False,
                }
                self.memory.add_episode(
                    user_id,
                    f"Requested clarification for category {category}.",
                )
                return response

            retrieval = agentic_retrieve(message, self.chunks)
            retrieval_action = retrieval.get("action")

            if retrieval_action == "answer":
                retrieved_chunks = retrieval.get("chunks", [])
                top_score = max(
                    (float(chunk.get("score", 0.0)) for chunk in retrieved_chunks),
                    default=0.0,
                )
                evidence_chunks = [
                    chunk
                    for chunk in retrieved_chunks
                    if float(chunk.get("score", 0.0)) >= EVIDENCE_THRESHOLD
                    and float(chunk.get("score", 0.0)) >= (0.75 * top_score)
                ]
                sentences = [
                    self._first_sentence(chunk.get("text", ""))
                    for chunk in evidence_chunks
                ]
                sentences = [sentence for sentence in sentences if sentence]
                citations = [
                    str(chunk.get("chunk_id"))
                    for chunk in evidence_chunks
                    if chunk.get("chunk_id")
                ]
                answer_text = " ".join(sentences)
                if not answer_text:
                    return self._safe_response(
                        "I could not establish enough evidence; a human office must review this request."
                    )

                response = {
                    "answer": answer_text,
                    "citations": citations,
                    "evidence_status": retrieval.get("evidence_status", "insufficient"),
                    "action": "answer",
                    "state": "CLOSED",
                    "trace": ["route_intent", "agentic_retrieve", "answer", "CLOSED"],
                    "next_steps": ["Review the cited guidance and consult the appropriate office if needed."],
                    "escalation_required": False,
                }
                self.memory.add_episode(
                    user_id,
                    f"Answered a request using category {category} knowledge.",
                )
                return response

            office_entry = get_office_route(category)
            create_escalation_ticket(message, category, user_id)
            response = {
                "answer": (
                    "The available evidence is insufficient for an answer; "
                    f"a human office must confirm it. {office_entry['office']} should review this request."
                ),
                "citations": [],
                "evidence_status": retrieval.get("evidence_status", "insufficient"),
                "action": retrieval_action,
                "state": "CLOSED",
                "trace": ["route_intent", "agentic_retrieve", "create_escalation_ticket", "CLOSED"],
                "next_steps": [f"Contact {office_entry['office']} for human confirmation."],
                "escalation_required": True,
            }
            self.memory.add_episode(
                user_id,
                f"Escalated request with insufficient evidence for category {category}.",
            )
            return response
        except Exception:
            return self._safe_response(
                "I could not safely process this request; a human office must review it."
            )
