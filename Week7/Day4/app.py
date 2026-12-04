import os
from flask import Flask, jsonify, request
from agent import answer_query
from retrieval import get_available_source_ids, rebuild_index, search_chunks

app = Flask(__name__)
rebuild_index()


@app.route("/search", methods=["GET"])
def search_route():
    query = request.args.get("q", "")
    return jsonify({"query": query, "results": search_chunks(query)}), 200


@app.route("/chat", methods=["POST"])
def chat_route():
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message must be a non-empty string"}), 400
    result = answer_query(message.strip())
    result["available_sources"] = sorted(get_available_source_ids())
    return jsonify(result), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="127.0.0.1", port=port, debug=False)
