"""A tiny Order Service that accepts API keys in the X-API-Key header."""
from flask import Flask, jsonify, request

from keys import check_key

app = Flask(__name__)


@app.get("/orders/<int:order_id>")
def read_order(order_id):
    status, client = check_key(request.headers.get("X-API-Key"), "orders.read")
    if status == 401:
        return jsonify(error="unknown or disabled key"), 401
    if status == 403:
        return jsonify(error="missing permission"), 403
    return jsonify(id=order_id, caller=client)
