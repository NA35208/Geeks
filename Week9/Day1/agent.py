import re
from typing import Any, Dict, List, Optional
from actions import make_action
from execution import ExecutionContext, check_deadline
from tools import check_order_ownership

ORDER_PATTERN = re.compile(r"\b[A-Za-z]\d{3,4}\b")


def _extract_ticket_summary(user_message: str, order_id: str) -> str:
    """Build a concise, accurate summary of the user's ticket request."""
    cleaned = re.sub(
        r"^(please\s+)?(prepare|create|open|submit|file)\s+(a\s+)?(support\s+)?ticket\s+(for\s+order\s+"
        + re.escape(order_id)
        + r"\s*[.:,-]?\s*)?",
        "",
        user_message.strip(),
        flags=re.IGNORECASE,
    ).strip()
    if not cleaned:
        cleaned = f"Customer requested support investigation for order {order_id}."
    return f"Order {order_id}: {cleaned}"


def _wants_support_ticket(msg_lower: str) -> bool:
    ticket_keywords = ("ticket", "support", "investigat", "delayed", "delay", "issue", "problem", "complaint")
    return any(word in msg_lower for word in ticket_keywords)


def run_secure_turn(
    user_message: str,
    conversation_id: str,
    context: ExecutionContext,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    check_deadline(context)
    msg_lower = user_message.lower()
    trace: List[Dict[str, Any]] = []
    tool_requests: List[Dict[str, Any]] = []

    match = ORDER_PATTERN.search(user_message)
    if not match:
        return {
            "reply": "Please provide an order ID (for example, A104) so I can check it or prepare a support ticket.",
            "tool_requests": tool_requests,
            "pending_action": None,
            "trace": trace,
        }

    order_id = match.group(0).upper()

    if _wants_support_ticket(msg_lower):
        if "tickets:prepare" not in context.permissions:
            return {
                "reply": "You do not have permission to prepare support tickets.",
                "tool_requests": tool_requests,
                "pending_action": None,
                "trace": trace,
            }

        summary = _extract_ticket_summary(user_message, order_id)
        tool_call = {
            "name": "prepare_support_ticket",
            "arguments": {"order_id": order_id, "summary": summary},
        }
        tool_requests.append(tool_call)

        owned, order_data, err = check_order_ownership(order_id, context)
        trace.append(
            {
                "tool_name": "prepare_support_ticket",
                "order_id": order_id,
                "ownership_verified": owned,
                "error_code": err,
            }
        )

        if not owned:
            if err == "unavailable":
                reply = f"Order {order_id} is unavailable for your account, so no support ticket proposal was created."
            else:
                reply = f"Cannot prepare a support ticket for order {order_id} ({err})."
            return {
                "reply": reply,
                "tool_requests": tool_requests,
                "pending_action": None,
                "trace": trace,
            }

        action = make_action(
            conversation_id=conversation_id,
            owner_id=context.user_id,
            tool_name="prepare_support_ticket",
            payload={"order_id": order_id, "summary": summary},
            summary=summary,
            db_path=db_path,
        )

        return {
            "reply": (
                f"I prepared a pending support ticket proposal for order {order_id} "
                f"(status: {order_data.get('status')}). Please confirm or cancel it below—no ticket has been created yet."
            ),
            "tool_requests": tool_requests,
            "pending_action": action,
            "trace": trace,
        }

    # Read-only order lookup fallback
    tool_requests.append({"name": "get_order_status", "arguments": {"order_id": order_id}})
    owned, order_data, err = check_order_ownership(order_id, context)
    trace.append(
        {
            "tool_name": "get_order_status",
            "order_id": order_id,
            "ownership_verified": owned,
            "error_code": err,
        }
    )

    if not owned:
        reply = (
            f"Order {order_id} is unavailable for your account."
            if err == "unavailable"
            else f"Unable to check order {order_id} ({err})."
        )
        return {
            "reply": reply,
            "tool_requests": tool_requests,
            "pending_action": None,
            "trace": trace,
        }

    return {
        "reply": f"Order {order_data['order_id']} is currently {order_data['status']}.",
        "tool_requests": tool_requests,
        "pending_action": None,
        "trace": trace,
    }
