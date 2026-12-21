"""Data schemas for document chunks and bot responses."""

from dataclasses import dataclass


@dataclass
class Chunk:
    """A section of a source document."""

    document_id: str
    title: str
    version: str
    effective_date: str
    section: str
    chunk_id: str
    text: str


@dataclass
class Response:
    """A bot response with supporting evidence metadata."""

    answer: str
    citations: list[str]
    next_steps: list[str]
    evidence_status: str
    escalation_required: bool

    def validate(self) -> None:
        """Raise ValueError when the evidence status is unsupported."""
        if self.evidence_status not in {"sufficient", "insufficient", "conflict"}:
            raise ValueError("evidence_status must be sufficient, insufficient, or conflict")
