from fraud.operations import choose, monitor, ROOT
import json
import pytest

rows = json.loads((ROOT / "capacity.json").read_text())["rows"]


def test_selection_is_blind_to_test_cost():
    before = choose(rows)
    changed = [dict(r, test=dict(r["test"], false_negatives=i*1000))
               for i, r in enumerate(rows)]
    assert choose(changed)["threshold"] == before["threshold"]
    with pytest.raises(ValueError):
        choose(rows, -1)


def test_shift_and_reset():
    windows = list(monitor([1]*1000+[0]*1000, rows[3]))
    assert windows[0]["investigate"]
    assert windows[1]["alerts"] == 0
    with pytest.raises(ValueError):
        list(monitor([float("nan")], rows[3]))
