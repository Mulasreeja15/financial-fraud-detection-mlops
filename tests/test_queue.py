from types import SimpleNamespace
from fraud.queue import route
import json
from pathlib import Path


def test_invalid_payload_is_redacted():
    event = SimpleNamespace(topic="risk-input", partition=1, offset=7, value=b'{"private":1}')
    assert route(event) == ("risk-invalid", b"risk-input:1:7", {"error":"invalid transaction"})


def test_slider_explanations():
    data = json.loads((Path(__file__).parents[1]/"contributions.json").read_text())
    assert len(data) == 51
    assert all(len(row)==30 and "base" in row for row in data)


def test_candidate_gate():
    from fraud.retrain import eligible
    assert eligible(0.7494600906404197, 0.7494600941367645)
    assert not eligible(0.749459, 0.7494600941367645)
    assert not eligible(float("nan"), 0.75)
