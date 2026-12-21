"""Loading and retrieval helpers for the offline knowledge base."""

import re
from dataclasses import asdict
from pathlib import Path

from app.schemas import Chunk


STOPWORDS = {
    "a", "am", "an", "and", "about", "are", "as", "at", "be", "by", "can",
    "cannot", "cant", "could", "did", "do", "does", "for", "from", "get",
    "got", "have", "has", "how", "i", "in", "is", "it", "me", "my", "need",
    "of", "on", "or", "please", "should", "that", "the", "there", "this",
    "to", "want", "what", "when", "where", "which", "who", "with", "would",
}


def load_chunks(kb_dir):
    """Load Markdown documents into section chunks."""
    chunks = []
    for path in sorted(Path(kb_dir).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title_match = re.search(r"(?m)^#\s+(.+)$", text)
        title = title_match.group(1).strip() if title_match else ""

        metadata = {}
        for line in text.splitlines():
            match = re.match(r"^(Document ID|Version|Effective date):\s*(.+)$", line, re.I)
            if match:
                metadata[match.group(1).lower().replace(" ", "_")] = match.group(2).strip()

        document_id = metadata.get("document_id", "")
        section_matches = list(re.finditer(r"(?m)^##\s+(.+?)\s*$", text))
        for index, section_match in enumerate(section_matches):
            section = section_match.group(1).strip()
            start = section_match.end()
            end = section_matches[index + 1].start() if index + 1 < len(section_matches) else len(text)
            section_text = text[start:end].strip()
            slug = re.sub(r"[^a-z0-9]+", "-", section.lower()).strip("-")
            chunk = Chunk(
                document_id=document_id,
                title=title,
                version=metadata.get("version", ""),
                effective_date=metadata.get("effective_date", ""),
                section=section,
                chunk_id=f"{document_id}#{slug}",
                text=section_text,
            )
            chunks.append(asdict(chunk))
    return chunks


def retrieve(query, chunks, k=3):
    """Retrieve the highest-scoring chunks for a query."""
    def stem(word):
        if len(word) > 5 and word.endswith("istration"):
            return word[:-len("istration")] + "ister"
        if len(word) > 5:
            for suffix in ("ation", "ion", "ing", "ed", "s"):
                if word.endswith(suffix):
                    return word[:-len(suffix)]
        return word

    query_words = []
    for word in re.findall(r"[a-z0-9]+", query.lower()):
        stemmed = stem(word)
        if word not in STOPWORDS and stemmed not in query_words:
            query_words.append(stemmed)
    if not query_words:
        return []

    matches = []
    for chunk in chunks:
        data = asdict(chunk) if isinstance(chunk, Chunk) else dict(chunk)
        heading_words = {
            stem(word)
            for word in re.findall(r"[a-z0-9]+", str(data.get("section", "")).lower())
        }
        body_words = {
            stem(word)
            for word in re.findall(r"[a-z0-9]+", str(data.get("text", "")).lower())
        }
        weighted_matches = sum(
            2 if word in heading_words else 1 if word in body_words else 0
            for word in query_words
        )
        matched = weighted_matches > 0
        if matched:
            result = dict(data)
            result["score"] = weighted_matches / (2 * len(query_words))
            matches.append(result)

    matches.sort(key=lambda item: item["score"], reverse=True)
    return matches[:max(0, k)]
