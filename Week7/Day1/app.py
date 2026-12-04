import os
from flask import Flask, jsonify, request, send_from_directory
from agent import run_assistant_turn
from memory import (
    ConversationNotFound,
    append_turn,
    create_conversation,
    init_db,
    list_conversations,
    load_conversation,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
DEFAULT_OWNER_ID = "demo-user-1"

app = Flask(__name__)
init_db()


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type,X-Owner-Id"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return response


def _get_owner_id() -> str:
    return request.headers.get("X-Owner-Id") or DEFAULT_OWNER_ID


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/conversations", methods=["GET", "POST"])
def conversations_route():
    owner_id = _get_owner_id()
    if request.method == "POST":
        conv_id = create_conversation(owner_id)
        return jsonify({"conversation_id": conv_id, "owner_id": owner_id, "turns": []}), 201
    return jsonify({"conversations": list_conversations(owner_id)}), 200


@app.route("/conversations/<conversation_id>", methods=["GET"])
def get_conversation_route(conversation_id: str):
    owner_id = _get_owner_id()
    try:
        data = load_conversation(conversation_id, owner_id)
        return jsonify(data), 200
    except ConversationNotFound:
        return jsonify({"error": "Conversation not found"}), 404


@app.route("/chat", methods=["POST"])
def chat_route():
    owner_id = _get_owner_id()
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "")
    conversation_id = payload.get("conversation_id")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message must be a non-empty string"}), 400

    if not conversation_id:
        conversation_id = create_conversation(owner_id)

    try:
        conv = load_conversation(conversation_id, owner_id)
    except ConversationNotFound:
        return jsonify({"error": "Conversation not found"}), 404

    result = run_assistant_turn(message.strip(), conv["turns"])
    saved_turn = append_turn(conversation_id, owner_id, message.strip(), result["reply"])

    return jsonify(
        {
            "conversation_id": conversation_id,
            "turn": saved_turn,
            "reply": result["reply"],
            "tool_events": result["tool_events"],
            "context_summary": {
                "stored_count": len(result["context"]["stored_turns"]),
                "retained_count": len(result["context"]["retained_turns"]),
                "omitted_count": len(result["context"]["omitted_turns"]),
            },
        }
    ), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="127.0.0.1", port=port, debug=False)
