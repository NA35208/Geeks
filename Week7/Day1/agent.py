import re
from typing import Any, Dict, List, Optional
from tools import get_order_status, search_policy

ORDER_PATTERN = re.compile(r"\b[A-Za-z]\d{3,4}\b")


def extract_order_id(text: str) -> Optional[str]:
    match = ORDER_PATTERN.search(text or "")
    return match.group(0).upper() if match else None


def find_order_in_history(retained_turns: List[Dict[str, Any]]) -> Optional[str]:
    for turn in reversed(retained_turns):
        found = extract_order_id(turn.get("user", "")) or extract_order_id(turn.get("assistant", ""))
        if found:
            return found
    return None


def inspect_context_window(history_turns: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
    all_turns = history_turns or []
    retained_turns = (history_turns or [])[-4:]
    omitted_count = max(0, len(all_turns) - len(retained_turns))
    return {
        "stored_turns": all_turns,
        "retained_turns": retained_turns,
        "omitted_turns": all_turns[:omitted_count],
    }


def run_assistant_turn(
    user_message: str, history_turns: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    context_info = inspect_context_window(history_turns)
    retained_turns = context_info["retained_turns"]
    tool_events: List[Dict[str, Any]] = []

    msg_lower = user_message.lower().strip()
    explicit_order_id = extract_order_id(user_message)
    context_order_id = find_order_in_history(retained_turns)
    target_order_id = explicit_order_id or context_order_id

    asks_status = any(
        kw in msg_lower
        for kw in ("status", "check", "where", "track", "again", "current", "order number")
    )
    asks_what_is_order = "what is my order number" in msg_lower
    asks_late_policy = any(
        kw in msg_lower for kw in ("late", "delay", "arrive", "policy", "refund", "return")
    )

    if asks_what_is_order:
        if context_order_id:
            reply = f"Your order number from our conversation is {context_order_id}."
        else:
            reply = "I do not have your order number in this conversation yet. Please provide your order number."
        return {
            "reply": reply,
            "tool_events": tool_events,
            "context": context_info,
        }

    if explicit_order_id and not asks_status and not asks_late_policy:
        reply = f"Got it, I have noted your order number {explicit_order_id}. How can I help you with it?"
        return {
            "reply": reply,
            "tool_events": tool_events,
            "context": context_info,
        }

    if asks_late_policy and not asks_status:
        policy_res = search_policy(user_message)
        tool_events.append({"tool": "search_policy", "input": {"query": user_message}, "output": policy_res})
        if target_order_id:
            reply = (
                f"Regarding order {target_order_id}: {policy_res['policy_text']}"
            )
        else:
            reply = policy_res["policy_text"]
        return {
            "reply": reply,
            "tool_events": tool_events,
            "context": context_info,
        }

    if asks_status:
        if not target_order_id:
            return {
                "reply": "Please provide your order number so I can check its current status.",
                "tool_events": tool_events,
                "context": context_info,
            }
        order_res = get_order_status(target_order_id)
        tool_events.append(
            {
                "tool": "get_order_status",
                "input": {"order_id": target_order_id},
                "output": order_res,
            }
        )
        if not order_res.get("found"):
            reply = f"Could not retrieve status for order {target_order_id}: {order_res.get('error')}."
        else:
            order = order_res["order"]
            parts = [f"Order {order['order_id']} is currently {order['status']}."]
            if order.get("carrier"):
                parts.append(f"Carrier: {order['carrier']}.")
            if order.get("delivery_estimate"):
                parts.append(f"Estimated delivery: {order['delivery_estimate']}.")
            if order.get("tracking_number"):
                parts.append(f"Tracking: {order['tracking_number']}.")
            reply = " ".join(parts)

        if asks_late_policy:
            policy_res = search_policy(user_message)
            tool_events.append({"tool": "search_policy", "input": {"query": user_message}, "output": policy_res})
            reply = f"{reply} {policy_res['policy_text']}"

        return {
            "reply": reply,
            "tool_events": tool_events,
            "context": context_info,
        }

    return {
        "reply": "How can I assist you with your order or support question today?",
        "tool_events": tool_events,
        "context": context_info,
    }
