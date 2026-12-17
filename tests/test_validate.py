import pytest
from lib.validate import parse_submission

GOOD = {"strokes": [[[10, 10], [20, 20]]], "width": 500, "height": 500}

def test_valid_payload():
    assert parse_submission(GOOD) == (GOOD["strokes"], 500, 500)

@pytest.mark.parametrize("bad", [
    [],                                                       # not a dict
    {"width": 500, "height": 500},                            # no strokes
    {**GOOD, "width": "500"},                                 # string width
    {**GOOD, "width": True},                                  # bool width
    {**GOOD, "width": 0},                                     # zero width
    {**GOOD, "strokes": "hello"},                             # strokes not a list
    {**GOOD, "strokes": []},                                  # empty drawing
    {**GOOD, "strokes": [["ab"]]},                            # point is a string
    {**GOOD, "strokes": [[[1, 2, 3]]]},                       # 3 numbers
    {**GOOD, "strokes": [[["x", 5]]]},                        # non-numeric coordinate
    {**GOOD, "strokes": [[[float("nan"), 5]]]},               # NaN
    {**GOOD, "strokes": [[[99999, 5]]]},                      # outside the canvas
    {**GOOD, "strokes": [[[1, 1]]] * 101},                    # too many strokes
    {**GOOD, "strokes": [[[1, 1]] * 5001]},                   # too many points
])
def test_invalid_payloads_raise_value_error(bad):
    with pytest.raises(ValueError):
        parse_submission(bad)