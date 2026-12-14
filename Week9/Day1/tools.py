import os
import requests
from time import perf_counter
from typing import Any, Dict, Optional, Tuple
from execution import ExecutionContext, check_deadline

ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://127.0.0.1:3001")
INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN", "dev-internal-token")

_HTTP_SESSION = requests.Session()
_HTTP_SESSION.trust_env = False

PREPARE_SUPPORT_TICKET_TOOL = {
    "type": "function",
    "function": {
        "name": "prepare_support_ticket",
        "description": (
            "Prepare a pending support ticket proposal for user confirmation. "
            "Does not create a ticket in the business system."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID such as A104"},
                "summary": {"type": "string", "description": "Concise summary of the customer issue"},
            },
            "required": ["order_id", "summary"],
            "additionalProperties": False,
        },
    },
}

TOOL_PERMISSIONS = {
    "get_order_status": "orders:read",
    "prepare_support_ticket": "tickets:prepare",
}


def _service_headers(context: ExecutionContext, extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    headers = {
        "X-Service-Token": INTERNAL_SERVICE_TOKEN,
        "X-User-Id": context.user_id,
        "X-Request-Id": context.request_id,
    }
    if extra:
        headers.update(extra)
    return headers


def check_order_ownership(
    order_id: str, context: ExecutionContext
) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
    """Verify order exists and belongs to context.user_id via the internal business service."""
    check_deadline(context)
    normalized_id = str(order_id or "").strip().upper()
    if not normalized_id:
        return False, None, "invalid_order_id"

    url = f"{ORDER_SERVICE_URL}/internal/orders/{normalized_id}"
    try:
        resp = _HTTP_SESSION.get(url, headers=_service_headers(context), timeout=3.0)
        if resp.status_code == 200:
            return True, resp.json(), None
        if resp.status_code == 404:
            return False, None, "unavailable"
        if resp.status_code == 401:
            return False, None, "internal_unauthorized"
        return False, None, f"http_{resp.status_code}"
    except requests.exceptions.RequestException:
        return False, None, "service_unreachable"


def create_support_ticket_in_business_service(
    action_id: str,
    order_id: str,
    summary: str,
    context: ExecutionContext,
) -> Dict[str, Any]:
    """
    Execute an already-approved support ticket creation using the stored payload
    and action_id as Idempotency-Key. Always re-checks order ownership first.
    """
    check_deadline(context)
    start = perf_counter()

    # Re-run order ownership verification at execution time.
    owned, order_data, err = check_order_ownership(order_id, context)
    if not owned:
        duration_ms = round((perf_counter() - start) * 1000, 3)
        if err == "service_unreachable" or (err and err.startswith("http_5")):
            return {
                "outcome": "uncertain",
                "error_code": err,
                "ownership_rechecked": True,
                "duration_ms": duration_ms,
                "data": None,
            }
        return {
            "outcome": "rejected",
            "error_code": err or "unavailable",
            "ownership_rechecked": True,
            "duration_ms": duration_ms,
            "data": None,
        }

    url = f"{ORDER_SERVICE_URL}/internal/tickets"
    headers = _service_headers(context, {"Idempotency-Key": action_id})
    payload = {
        "order_id": str(order_id).strip().upper(),
        "summary": str(summary).strip(),
        "action_id": action_id,
    }

    try:
        resp = _HTTP_SESSION.post(url, headers=headers, json=payload, timeout=3.0)
        duration_ms = round((perf_counter() - start) * 1000, 3)
        if resp.status_code in (200, 201):
            return {
                "outcome": "completed",
                "error_code": None,
                "ownership_rechecked": True,
                "order_status": order_data.get("status") if order_data else None,
                "duration_ms": duration_ms,
                "data": resp.json(),
            }
        if resp.status_code == 409:
            return {
                "outcome": "conflict",
                "error_code": "idempotency_conflict",
                "ownership_rechecked": True,
                "duration_ms": duration_ms,
                "data": resp.json(),
            }
        if resp.status_code in (400, 401, 403, 404):
            return {
                "outcome": "rejected",
                "error_code": f"http_{resp.status_code}",
                "ownership_rechecked": True,
                "duration_ms": duration_ms,
                "data": resp.json() if resp.content else None,
            }
        return {
            "outcome": "uncertain",
            "error_code": f"http_{resp.status_code}",
            "ownership_rechecked": True,
            "duration_ms": duration_ms,
            "data": None,
        }
    except requests.exceptions.RequestException as exc:
        duration_ms = round((perf_counter() - start) * 1000, 3)
        return {
            "outcome": "uncertain",
            "error_code": "service_unreachable",
            "error_detail": str(exc),
            "ownership_rechecked": True,
            "duration_ms": duration_ms,
            "data": None,
        }


def fetch_user_tickets(context: ExecutionContext) -> Dict[str, Any]:
    url = f"{ORDER_SERVICE_URL}/internal/tickets"
    try:
        resp = _HTTP_SESSION.get(url, headers=_service_headers(context), timeout=3.0)
        if resp.status_code == 200:
            return {"status": "ok", "tickets": resp.json().get("tickets", [])}
        return {"status": "error", "error_code": f"http_{resp.status_code}", "tickets": []}
    except requests.exceptions.RequestException:
        return {"status": "error", "error_code": "service_unreachable", "tickets": []}
