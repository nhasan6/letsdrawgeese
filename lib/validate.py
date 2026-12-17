import math

MAX_BODY_BYTES = 200000
MAX_STROKES = 100
MAX_POINTS = 5000
MAX_CANVAS = 5000

def _is_number(v) -> bool:
    """checks if number is an int or float, and is not a bool or special value (nan, inf, -inf))"""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def _is_int(v) -> bool:
    """checks if number is an int and is not a bool"""
    return isinstance(v, int) and not isinstance(v, bool)

def parse_submission(payload) -> tuple[list, int, int]:
    """Checks the decoded JSON body. Returns (strokes, width, height). Raises ValueError if invalid."""

    if not isinstance(payload, dict):
        raise ValueError("payload needs to be a JSON dict")

    width = payload.get("width")
    height = payload.get("height")
    strokes = payload.get("strokes")

    if not (_is_int(width) and 1 <= width <= MAX_CANVAS):
     raise ValueError("invalid width")
    if not (_is_int(height) and 1 <= height <= MAX_CANVAS):
        raise ValueError("invalid height")
    if not isinstance(strokes, list) or not 1 <= len(strokes):
        raise ValueError("no drawing exists")
    if not (len(strokes) <= MAX_STROKES):
        raise ValueError("drawing too large")

    num_points = 0
    for stroke in strokes:
        if not isinstance(stroke, list):
            raise ValueError("stroke needs to be a list of points")
        for point in stroke:
            if not (isinstance(point, list) and len(point) == 2):
                raise ValueError("points must have exactly 2 elements: x and y coord")
            x, y = point
            if not(_is_number(x) and _is_number(y)):
                raise ValueError("coordinates must be numbers")
            if not (-10 <= x <= width + 10 and -10 <= y <= height + 10):
                raise ValueError("point outside canvas")

            num_points += 1
            if num_points > MAX_POINTS:
                raise ValueError("drawing is too large")

    return strokes, width, height
