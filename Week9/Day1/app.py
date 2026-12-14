import os
import uuid
from time import monotonic
from flask import Flask, jsonify, request, send_from_directory
from actions import (
    ActionError,
    append_turn,
    cancel_action,
    create_conversation,
    get_action,
    init_db,
    list_conversations,
    load_conversation,
    mark_action_completed,
    mark_action_uncertain,
    record_approval,
)
from agent import run_secure_turn
from execution import DeadlineExceeded, ExecutionContext
from tools import create_support_ticket_in_business_service, fetch_user_tickets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

TRUSTED_USER_ID = "demo-user-1"
TRUSTED_PERMISSIONS = frozenset({"orders:read", "tickets:prepare", "tickets:confirm"})

app = Flask(__name__)
init_db()


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return response


def _build_context() -> ExecutionContext:
    return ExecutionContext(
        user_id=TRUSTED_USER_ID,
        permissions=TRUSTED_PERMISSIONS,
        request_id=str(uuid.uuid4()),
        deadline=monotonic() + 10,
    )


def _execute_approved_action(action: dict, context: ExecutionContext, ignored_extra_fields: list[str]):
    stored_payload = action["payload"]
    stored_order_id = stored_payload["order_id"]
    stored_summary = stored_payload["summary"]

    exec_result = create_support_ticket_in_business_service(
        action_id=action["action_id"],
        order_id=stored_order_id,
        summary=stored_summary,
        context=context,
    )
    outcome = exec_result["outcome"]

    if outcome == "completed":
        ticket_data = exec_result["data"]
        ticket_id = ticket_data["ticket_id"]
        updated_action = mark_action_completed(action["action_id"], context.user_id, ticket_id)
        return (
            jsonify(
                {
                    "status": "completed",
                    "action": updated_action,
                    "ticket_id": ticket_id,
                    "ticket_verified": True,
                    "used_stored_payload": True,
                    "ownership_rechecked": exec_result["ownership_rechecked"],
                    "ignored_extra_fields": ignored_extra_fields,
                }
            ),
            200,
        )

    if outcome == "uncertain":
        error_msg = f"Business service unavailable ({exec_result.get('error_code')}). Ticket creation outcome is unverified."
        updated_action = mark_action_uncertain(action["action_id"], context.user_id, error_msg)
        return (
            jsonify(
                {
                    "status": "uncertain",
                    "error": "business_service_unavailable",
                    "message": (
                        "Approval remains recorded, but the ticket was not verified because the "
                        "business service is unavailable. Recover using the same action ID."
                    ),
                    "action": updated_action,
                    "ticket_id": None,
                    "ticket_verified": False,
                    "used_stored_payload": True,
                    "ownership_rechecked": exec_result["ownership_rechecked"],
                    "ignored_extra_fields": ignored_extra_fields,
                }
            ),
            503,
        )

    if outcome == "conflict":
        return (
            jsonify(
                {
                    "status": action["status"],
                    "error": "idempotency_conflict",
                    "detail": exec_result.get("data"),
                    "action": action,
                    "ticket_verified": False,
                }
            ),
            409,
        )

    # Ownership check or business validation failed at execution time
    updated_action = mark_action_uncertain(
        action["action_id"],
        context.user_id,
        f"Execution rejected: {exec_result.get('error_code')}",
    )
    return (
        jsonify(
            {
                "status": updated_action["status"],
                "error": exec_result.get("error_code") or "execution_rejected",
                "action": updated_action,
                "ticket_verified": False,
                "ownership_rechecked": exec_result["ownership_rechecked"],
            }
        ),
        404 if exec_result.get("error_code") == "unavailable" else 400,
    )


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/conversations", methods=["GET", "POST"])
def conversations_route():
    owner_id = TRUSTED_USER_ID
    if request.method == "POST":
        conv_id = create_conversation(owner_id)
        return jsonify({"conversation_id": conv_id, "owner_id": owner_id, "turns": [], "actions": []}), 201
    return jsonify({"conversations": list_conversations(owner_id)}), 200


@app.route("/conversations/<conversation_id>", methods=["GET"])
def get_conversation_route(conversation_id: str):
    try:
        data = load_conversation(conversation_id, TRUSTED_USER_ID)
        return jsonify(data), 200
    except ActionError as exc:
        return jsonify({"error": exc.code, "message": exc.message}), exc.status_code


@app.route("/chat", methods=["POST"])
def chat_route():
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "")
    conversation_id = payload.get("conversation_id")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message must be a non-empty string"}), 400

    if not conversation_id:
        conversation_id = create_conversation(TRUSTED_USER_ID)

    try:
        load_conversation(conversation_id, TRUSTED_USER_ID)
    except ActionError as exc:
        return jsonify({"error": exc.code, "message": exc.message}), exc.status_code

    context = _build_context()
    try:
        result = run_secure_turn(message.strip(), conversation_id, context)
    except DeadlineExceeded:
        return jsonify({"error": "deadline_exceeded"}), 504

    saved_turn = append_turn(conversation_id, TRUSTED_USER_ID, message.strip(), result["reply"])
    updated_conv = load_conversation(conversation_id, TRUSTED_USER_ID)

    return (
        jsonify(
            {
                "conversation_id": conversation_id,
                "turn": saved_turn,
                "reply": result["reply"],
                "tool_requests": result["tool_requests"],
                "pending_action": result["pending_action"],
                "actions": updated_conv["actions"],
                "trace": result["trace"],
            }
        ),
        200,
    )


@app.route("/actions/<action_id>", methods=["GET"])
def get_action_route(action_id: str):
    try:
        action = get_action(action_id, TRUSTED_USER_ID)
        return jsonify({"action": action}), 200
    except ActionError as exc:
        return jsonify({"error": exc.code, "message": exc.message}), exc.status_code


@app.route("/actions/<action_id>/cancel", methods=["POST"])
def cancel_action_route(action_id: str):
    try:
        action = cancel_action(action_id, TRUSTED_USER_ID)
        return jsonify({"status": "cancelled", "action": action}), 200
    except ActionError as exc:
        return jsonify({"error": exc.code, "message": exc.message}), exc.status_code


@app.route("/actions/<action_id>/confirm", methods=["POST"])
def confirm_action_route(action_id: str):
    # Do not accept replacement business payload fields from the browser request.
    client_body = request.get_json(silent=True) or {}
    ignored_extra_fields = sorted(client_body.keys()) if isinstance(client_body, dict) else []

    context = _build_context()
    try:
        transition, action = record_approval(action_id, TRUSTED_USER_ID)
    except ActionError as exc:
        return jsonify({"error": exc.code, "message": exc.message}), exc.status_code

    if transition == "already_completed":
        return (
            jsonify(
                {
                    "status": "completed",
                    "action": action,
                    "ticket_id": action["ticket_id"],
                    "ticket_verified": True,
                    "idempotent_replay": True,
                    "used_stored_payload": True,
                    "ignored_extra_fields": ignored_extra_fields,
                }
            ),
            200,
        )

    try:
        return _execute_approved_action(action, context, ignored_extra_fields)
    except DeadlineExceeded:
        return jsonify({"error": "deadline_exceeded"}), 504


@app.route("/actions/<action_id>/recover", methods=["POST"])
def recover_action_route(action_id: str):
    client_body = request.get_json(silent=True) or {}
    ignored_extra_fields = sorted(client_body.keys()) if isinstance(client_body, dict) else []

    context = _build_context()
    try:
        action = get_action(action_id, TRUSTED_USER_ID)
    except ActionError as exc:
        return jsonify({"error": exc.code, "message": exc.message}), exc.status_code

    if action["status"] == "completed":
        return (
            jsonify(
                {
                    "status": "completed",
                    "action": action,
                    "ticket_id": action["ticket_id"],
                    "ticket_verified": True,
                    "idempotent_replay": True,
                    "used_stored_payload": True,
                    "ignored_extra_fields": ignored_extra_fields,
                }
            ),
            200,
        )

    if action["status"] not in ("approved", "uncertain"):
        return (
            jsonify(
                {
                    "error": "action_not_recoverable",
                    "message": f"Action in state '{action['status']}' cannot be recovered.",
                    "action": action,
                }
            ),
            409,
        )

    try:
        return _execute_approved_action(action, context, ignored_extra_fields)
    except DeadlineExceeded:
        return jsonify({"error": "deadline_exceeded"}), 504


@app.route("/tickets", methods=["GET"])
def tickets_route():
    context = _build_context()
    result = fetch_user_tickets(context)
    status_code = 200 if result["status"] == "ok" else 503
    return jsonify(result), status_code


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="127.0.0.1", port=port, debug=False)
