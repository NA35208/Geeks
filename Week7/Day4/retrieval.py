import hashlib
import os
import re
from typing import Any, Dict, List, Optional, Set

POLICY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "policies.md")

SYNONYM_MAP = {
    "parcel": "delivery",
    "package": "delivery",
    "shipment": "delivery",
    "shipping": "delivery",
    "forever": "delay",
    "late": "delay",
    "delayed": "delay",
    "slow": "delay",
    "stuck": "delay",
    "wait": "delay",
    "waiting": "delay",
    "returning": "return",
    "returns": "return",
    "returned": "return",
    "refunds": "refund",
    "refunded": "refund",
    "processing": "process",
    "approved": "approve",
    "photos": "photo",
    "picture": "photo",
    "pictures": "photo",
    "images": "photo",
    "damaged": "damage",
    "broken": "damage",
    "defective": "damage",
    "help": "support",
    "now": "support",
    "days": "day",
    "windows": "window",
    "delivered": "delivery",
}

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "to", "of", "in", "for",
    "on", "with", "my", "what", "how", "long", "do", "i", "have", "it",
    "and", "or", "if", "this", "does", "taking", "start", "by", "from",
}


def normalize_tokens(text: str) -> Set[str]:
    raw_tokens = re.findall(r"[a-z0-9]+", text.lower())
    normalized: Set[str] = set()
    for token in raw_tokens:
        if token in STOP_WORDS:
            continue
        mapped = SYNONYM_MAP.get(token, token)
        if mapped.endswith("ing") and len(mapped) > 5:
            mapped = mapped[:-3]
        elif mapped.endswith("ed") and len(mapped) > 4:
            mapped = mapped[:-2]
        elif mapped.endswith("s") and len(mapped) > 3 and mapped not in ("days", "hours"):
            mapped = mapped[:-1]
        mapped = SYNONYM_MAP.get(mapped, mapped)
        if mapped not in STOP_WORDS:
            normalized.add(mapped)
    return normalized


def _slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def build_index(policy_path: Optional[str] = None) -> List[Dict[str, Any]]:
    path = policy_path or os.environ.get("DAY4_POLICY_FILE", POLICY_FILE)
    with open(path, "r", encoding="utf-8") as handle:
        content = handle.read()

    sections = re.split(r"^##\s+", content.strip(), flags=re.MULTILINE)
    chunks: List[Dict[str, Any]] = []
    for block in sections:
        block = block.strip()
        if not block:
            continue
        lines = block.splitlines()
        section = lines[0].strip()
        body = " ".join(line.strip() for line in lines[1:] if line.strip())
        digest = hashlib.sha1(f"{section}\n{body}".encode("utf-8")).hexdigest()[:8]
        source_id = f"{_slugify(section)}-{digest}"
        tokens = normalize_tokens(f"{section} {body}")
        chunks.append(
            {
                "source_id": source_id,
                "section": section,
                "text": body,
                "tokens": tokens,
            }
        )
    return chunks


_INDEX: List[Dict[str, Any]] = build_index()


def rebuild_index(policy_path: Optional[str] = None) -> List[Dict[str, Any]]:
    global _INDEX
    _INDEX = build_index(policy_path)
    return _INDEX


def get_available_source_ids() -> Set[str]:
    return {chunk["source_id"] for chunk in _INDEX}


def search_chunks(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    query_tokens = normalize_tokens(query)
    scored: List[Dict[str, Any]] = []

    for chunk in _INDEX:
        overlap = query_tokens.intersection(chunk["tokens"])
        score = len(overlap) / max(1, len(query_tokens))
        scored.append(
            {
                "source_id": chunk["source_id"],
                "section": chunk["section"],
                "text": chunk["text"],
                "keyword_score": round(score, 4),
                "matched_terms": sorted(overlap),
            }
        )

    scored.sort(key=lambda item: item["keyword_score"], reverse=True)
    return [item for item in scored[:top_k] if item["keyword_score"] > 0]
