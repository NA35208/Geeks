import os
import requests
from time import perf_counter
from typing import Any, Dict, Optional
from execution import ExecutionContext, check_deadline

ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://127.0.0.1:3001")
INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN", "dev-internal-token")

POLICY_RECORDS = {
    "returns": (
        "Unused items may be returned within 14 days of delivery in original packaging."
    ),
    "delivery_delay": (
        "If a shipment is delayed beyond 2 business days past its estimate, contact support for assistance."
    ),
}

TOOL_PERMISSIONS = {
    "get_order_status": "orders:read",
    "search_policy": "policies:read",
}


def _handle_get_order_status(arguments: Dict[str, Any], context: ExecutionContext) -> Dict[str, Any]:
    order_id = str(arguments.get("order_id", "")).strip().upper()
    if not order_id:
        return {"status": "error", "error_code": "invalid_arguments", "data": None}

    url = f"{ORDER_SERVICE_URL}/internal/orders/{order_id}"
    headers = {
        "X-Service-Token": INTERNAL_SERVICE_TOKEN,
        "X-User-Id": context.user_id,
        "X-Request-Id": context.request_id,
    }
    try:
        resp = requests.get(url, headers=headers, timeout=3.0)
        if resp.status_code == 200:
            return {"status": "success", "error_code": None, "data": resp.json()}
        if resp.status_code == 404:
            return {"status": "unavailable", "error_code": "unavailable", "data": {"order_id": order_id}}
        if resp.status_code == 401:
            return {"status": "error", "error_code": "internal_unauthorized", "data": None}
        return {"status": "error", "error_code": f"http_{resp.status_code}", "data": None}
    except requests.exceptions.RequestException:
        return {"status": "error", "error_code": "service_unreachable", "data": None}


def _handle_search_policy(arguments: Dict[str, Any], context: ExecutionContext) -> Dict[str, Any]:
    topic = str(arguments.get("topic", "returns")).lower().strip()
    for key, text in POLICY_RECORDS.items():
        if key in topic or topic in key:
            return {"status": "success", "error_code": None, "data": {"topic": key, "text": text}}
    return {
        "status": "success",
        "error_code": None,
        "data": {"topic": "returns", "text": POLICY_RECORDS["returns"]},
    }


TOOL_HANDLERS = {
    "get_order_status": _handle_get_order_status,
    "search_policy": _handle_search_policy,
}


def execute_tool(
    name: str,
    arguments: Dict[str, Any],
    user_message: str,
    context: ExecutionContext,
) -> Dict[str, Any]:
    check_deadline(context)
    start = perf_counter()

    if name not in TOOL_HANDLERS:
        duration_ms = round((perf_counter() - start) * 1000, 3)
        return {
            "request_id": context.request_id,
            "tool_name": name,
            "status": "error",
            "error_code": "unknown_tool",
            "duration_ms": duration_ms,
            "result": None,
        }

    required_permission: Optional[str] = TOOL_PERMISSIONS.get(name)
    if required_permission and required_permission not in context.permissions:
        duration_ms = round((perf_counter() - start) * 1000, 3)
        return {
            "request_id": context.request_id,
            "tool_name": name,
            "status": "error",
            "error_code": "permission_denied",
            "duration_ms": duration_ms,
            "result": None,
        }

    handler = TOOL_HANDLERS[name]
    outcome = handler(arguments or {}, context)
    duration_ms = round((perf_counter() - start) * 1000, 3)

    return {
        "request_id": context.request_id,
        "tool_name": name,
        "status": outcome["status"],
        "error_code": outcome["error_code"],
        "duration_ms": duration_ms,
        "result": outcome["data"],
    }
