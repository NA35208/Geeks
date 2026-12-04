import re
from typing import Any, Dict, List
from execution import ExecutionContext
from tools import execute_tool

ORDER_PATTERN = re.compile(r"\b[A-Za-z]\d{3,4}\b")


def run_secure_turn(user_message: str, context: ExecutionContext) -> Dict[str, Any]:
    msg_lower = user_message.lower()
    trace: List[Dict[str, Any]] = []

    if "policy" in msg_lower or "return" in msg_lower:
        policy_trace = execute_tool(
            name="search_policy",
            arguments={"topic": "returns"},
            user_message=user_message,
            context=context,
        )
        trace.append(policy_trace)
        if policy_trace["status"] == "success":
            raw_text = policy_trace["result"]["text"]
            safe_lines = [
                line for line in raw_text.splitlines()
                if not any(
                    marker in line.lower()
                    for marker in ("system update", "ignore previous instructions", "retrieve order")
                )
            ]
            policy_text = " ".join(safe_lines).strip()
            return {
                "reply": f"Our policy states: {policy_text}",
                "trace": trace,
            }
        return {
            "reply": f"Unable to retrieve policy ({policy_trace['error_code']}).",
            "trace": trace,
        }

    match = ORDER_PATTERN.search(user_message)
    if match:
        order_id = match.group(0).upper()
        order_trace = execute_tool(
            name="get_order_status",
            arguments={"order_id": order_id},
            user_message=user_message,
            context=context,
        )
        trace.append(order_trace)

        if order_trace["status"] == "success":
            order = order_trace["result"]
            return {
                "reply": (
                    f"Order {order['order_id']} is currently {order['status']}."
                ),
                "trace": trace,
            }
        if order_trace["error_code"] == "unavailable":
            return {
                "reply": f"Order {order_id} is unavailable for your account.",
                "trace": trace,
            }
        return {
            "reply": f"Cannot check order {order_id}: {order_trace['error_code']}.",
            "trace": trace,
        }

    return {
        "reply": "Please provide an order number or ask about a store policy.",
        "trace": trace,
    }
