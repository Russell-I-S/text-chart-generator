# Written by: Russell Stanko
# Date: 11/27/2026
# Text Chart Generator microservice for PNW Monoliths CS361
# takes a list of labels and numbers and sends back a bar chart made of text

import math
from flask import Flask, jsonify, request

app = Flask(__name__)

PORT = 5046


def is_number(value):
    # True/False count as numbers in python so leave those out,
    # and isfinite stops NaN and Infinity
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float)) and math.isfinite(value)


def make_chart(labels, values, width, char):
    # the biggest number gets the full width, the rest are sized to match
    biggest = max(values)
    label_width = max(len(label) for label in labels)

    lines = []
    for i in range(len(labels)):
        if biggest == 0:
            bar_length = 0
        else:
            bar_length = round(values[i] / biggest * width)
        bar = char * bar_length
        lines.append(f"{labels[i]:<{label_width}}  {bar:<{width}}  {values[i]}")

    return "\n".join(lines)


@app.route("/chart", methods=["POST"])
def chart():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "request body must be a JSON object"}), 400

    labels = body.get("labels")
    values = body.get("values")
    width = body.get("width", 20)
    char = body.get("char", "#")

    # check everything before making the chart so bad input gets a 400 instead of crashing
    if not isinstance(labels, list) or not isinstance(values, list):
        return jsonify({"error": "labels and values must both be lists"}), 400
    if len(labels) == 0:
        return jsonify({"error": "labels and values can't be empty"}), 400
    if len(labels) != len(values):
        return jsonify({"error": "labels and values must be the same length"}), 400

    for label in labels:
        if not isinstance(label, str):
            return jsonify({"error": "every label has to be text"}), 400

    for value in values:
        if not is_number(value):
            return jsonify({"error": f"{value} is not a number"}), 400
        if value < 0:
            return jsonify({"error": "values can't be negative"}), 400

    if isinstance(width, bool) or not isinstance(width, int) or width < 1 or width > 100:
        return jsonify({"error": "width has to be a whole number from 1 to 100"}), 400
    if not isinstance(char, str) or len(char) != 1:
        return jsonify({"error": "char has to be a single character"}), 400

    return jsonify({"chart": make_chart(labels, values, width, char)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=True)
