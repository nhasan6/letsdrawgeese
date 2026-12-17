import json
import uuid
from datetime import datetime, timezone
from flask import Flask, jsonify, request

from lib.save_data import append_row
from lib.stroke5 import to_stroke5
from lib.validate import MAX_BODY_BYTES, parse_submission

MAX_CELL_CHARS = 45_000

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_BODY_BYTES  # reject bodies over 200 KB before reading them

# POST a new drawing to the spreadhseet
@app.route("/api/submit", methods=["POST"])
def submit_drawing():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify(ok=False, error="Expected JSON"), 400

    try:
        strokes, width, height = parse_submission(data)
        stroke5 = to_stroke5(strokes)
    except ValueError:
        return jsonify(ok=False, error="Invalid drawing"), 400

    cell = json.dumps(stroke5, separators=(",", ":"))
    if len(cell) > MAX_CELL_CHARS:
        return jsonify(ok=False, error="Drawing is too large"), 413

    row_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        append_row([row_id, timestamp, width, height, len(stroke5), cell])
    except Exception as e:
        app.logger.error("append failed: %s", type(e).__name__)  # the error type only
        return jsonify(ok=False, error="Could not save, please try again"), 502

    return jsonify(ok=True, id=row_id), 201

@app.errorhandler(413)
def too_large(_):
    return jsonify(ok=False, error="Drawing too large"), 413