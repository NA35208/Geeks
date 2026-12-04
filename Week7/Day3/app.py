import os
import uuid
from time import monotonic
from flask import Flask, jsonify, request
from agent import run_secure_turn
from execution import DeadlineExceeded, ExecutionContext

app = Flask(__name__)

TRUSTED_USER_ID = "demo-user-1"
TRUSTED_PERMISSIONS = frozenset({"orders:read", "policies:read"})


@app.route("/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message must be a non-empty string"}), 400

    context = ExecutionContext(
        user_id=TRUSTED_USER_ID,
        permissions=TRUSTED_PERMISSIONS,
        request_id=str(uuid.uuid4()),
        deadline=monotonic() + 10,
    )

    try:
        result = run_secure_turn(message.strip(), context)
        return jsonify(result), 200
    except DeadlineExceeded:
        return jsonify({"error": "deadline_exceeded"}), 504


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="127.0.0.1", port=port, debug=False)
