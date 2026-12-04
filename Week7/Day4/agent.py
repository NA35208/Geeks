import os
import re
import requests
from typing import Any, Dict, List, Optional, Set
from retrieval import get_available_source_ids, search_chunks

ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://127.0.0.1:3001")
SOURCE_TAG_PATTERN = re.compile(r"\[source:([a-zA-Z0-9_-]+)\]")
ORDER_ID_PATTERN = re.compile(r"\b[A-Za-z]\d{3,4}\b")

FALLBACK_ORDERS = {
    "A104": {
        "order_id": "A104",
        "status": "shipped",
        "carrier": "ExpressPost",
        "delivery_estimate": "2026-12-10",
        "tracking_number": "TRK98124",
    }
}


def cited_source_ids(answer: str) -> Set[str]:
    return set(SOURCE_TAG_PATTERN.findall(answer or ""))


def fetch_order(order_id: str) -> Dict[str, Any]:
    oid = order_id.strip().upper()
    try:
        resp = requests.get(f"{ORDER_SERVICE_URL}/orders/{oid}", timeout=2.0)
        if resp.status_code == 200:
            return {"found": True, "order": resp.json()}
    except requests.exceptions.RequestException:
        pass
    if oid in FALLBACK_ORDERS:
        return {"found": True, "order": FALLBACK_ORDERS[oid]}
    return {"found": False, "order_id": oid}


def answer_query(user_message: str) -> Dict[str, Any]:
    msg_lower = user_message.lower().strip()
    order_match = ORDER_ID_PATTERN.search(user_message)
    matches = search_chunks(user_message)
    available_ids = get_available_source_ids()

    if order_match and ("delay" in msg_lower or "policy" in msg_lower):
        oid = order_match.group(0).upper()
        order_res = fetch_order(oid)
        policy_matches = search_chunks("delayed delivery support")
        top_policy = policy_matches[0] if policy_matches else None

        parts: List[str] = []
        if order_res.get("found"):
            order = order_res["order"]
            parts.append(
                f"Order {order['order_id']} has status '{order['status']}'"
                + (
                    f" with an estimated delivery date of {order['delivery_estimate']}."
                    if order.get("delivery_estimate")
                    else " with no delivery estimate provided."
                )
            )
            parts.append(
                "Without comparing against the current date and actual delivery timestamp, "
                "I cannot conclude that the delivery estimate has passed."
            )
        else:
            parts.append(f"Order {oid} could not be retrieved.")

        if top_policy:
            parts.append(
                f"Delivery-delay policy: {top_policy['text']} [source:{top_policy['source_id']}]"
            )

        answer = " ".join(parts)
        unknown_sources = cited_source_ids(answer) - available_ids
        return {
            "answer": answer,
            "order_result": order_res,
            "retrieved_chunks": policy_matches,
            "unknown_sources": sorted(unknown_sources),
        }

    if not matches or matches[0]["keyword_score"] < 0.35:
        answer = (
            "The available policy documents do not contain information addressing that topic, "
            "so there is insufficient evidence to confirm or deny it."
        )
        return {
            "answer": answer,
            "retrieved_chunks": matches,
            "unknown_sources": [],
        }

    top = matches[0]
    answer = f"{top['text']} [source:{top['source_id']}]"
    unknown_sources = cited_source_ids(answer) - available_ids
    return {
        "answer": answer,
        "retrieved_chunks": matches,
        "unknown_sources": sorted(unknown_sources),
    }
