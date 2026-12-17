import json
import pytest
from lib.stroke5 import to_stroke5

EXAMPLE = [[[0, 0], [10, 0], [10, 10]], [[20, 20], [25, 20]]]

def test_worked_example():
    assert to_stroke5(EXAMPLE, normalize=False, tolerance=0) == [
        [10, 0, 1, 0, 0], [0, 10, 0, 1, 0], [10, 10, 1, 0, 0], [5, 0, 0, 1, 0], [0, 0, 0, 0, 1],
    ]

def test_output_is_plain_ints_and_json_safe():
    rows = to_stroke5(EXAMPLE)
    assert all(type(v) is int for row in rows for v in row)
    json.dumps(rows)

def test_pen_states_one_hot_and_single_end():
    rows = to_stroke5(EXAMPLE)
    assert all(sum(r[2:]) == 1 for r in rows)
    assert [r[4] for r in rows].count(1) == 1 and rows[-1][4] == 1
    assert sum(r[3] for r in rows) == 2          # one pen-lift per stroke

@pytest.mark.parametrize("bad", [[], [[]], [[[1, 1]]]])
def test_empty_or_dots_only_raises(bad):
    with pytest.raises(ValueError):
        to_stroke5(bad)