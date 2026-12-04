import os
import requests
from typing import Any, Dict

ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://127.0.0.1:3001")

POLICIES = {
    "late": (
        "If an order arrives late or exceeds its delivery estimate by 2 or more business days, "
        "contact support with your order number to request a shipping fee refund or a priority replacement."
    ),
    "delay": (
        "For delayed shipments currently in transit, monitor the carrier tracking link and notify support "
        "if no tracking update occurs within 48 hours."
    ),
    "return": (
        "Unused items may be returned within 14 days of delivery in original packaging with proof of purchase."
    ),
}


def get_order_status(order_id: str) -> Dict[str, Any]:
    oid = order_id.strip().upper()
    url = f"{ORDER_SERVICE_URL}/orders/{oid}"
    try:
        resp = requests.get(url, timeout=3.0)
        if resp.status_code == 200:
            return {"found": True, "http_status": 200, "order": resp.json()}
        return {
            "found": False,
            "http_status": resp.status_code,
            "error": resp.json().get("error", "Order not found"),
            "order_id": oid,
        }
    except requests.exceptions.RequestException as exc:
        return {
            "found": False,
            "http_status": None,
            "error": f"Order service unreachable: {exc}",
            "order_id": oid,
        }


def search_policy(query: str) -> Dict[str, Any]:
    q = query.lower()
    if any(k in q for k in ("late", "delay", "arrives", "behind")):
        return {"found": True, "topic": "late", "policy_text": POLICIES["late"]}
    if "return" in q or "refund" in q:
        return {"found": True, "topic": "return", "policy_text": POLICIES["return"]}
    return {"found": True, "topic": "delay", "policy_text": POLICIES["delay"]}
