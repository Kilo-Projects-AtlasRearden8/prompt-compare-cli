import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from prompt_compare.compare import compare, side_by_side


def fake_response(payload):
    mock = MagicMock()
    mock.read.return_value = json.dumps(payload).encode("utf-8")
    mock.status = 200
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False
    return mock


def responder_factory(payloads):
    def responder(url, *args, **kwargs):
        target = getattr(url, "full_url", url)
        mock = MagicMock()
        for key, payload in payloads.items():
            if key in target:
                mock.read.return_value = json.dumps(payload).encode("utf-8")
                break
        else:
            raise AssertionError("unexpected url: " + str(target))
        mock.__enter__.return_value = mock
        mock.__exit__.return_value = False
        return mock

    return responder


def test_compare_runs_both_endpoints_and_saves(tmp_path):
    payloads = {
        "endpoint-a": {"choices": [{"message": {"content": "answer from a"}}]},
        "endpoint-b": {"choices": [{"message": {"content": "answer from b"}}]},
    }
    with patch(
        "prompt_compare.client.urllib.request.urlopen",
        side_effect=responder_factory(payloads),
    ):
        outcome = compare(
            prompt="what is an api key",
            endpoint_a="http://endpoint-a.test",
            model_a="model-a",
            endpoint_b="http://endpoint-b.test",
            model_b="model-b",
            run_dir=tmp_path,
        )
    assert outcome["result_a"].content == "answer from a"
    assert outcome["result_b"].content == "answer from b"
    assert "model-a" in outcome["diff"]
    assert "model-b" in outcome["diff"]
    assert outcome["ran_at"]
    json_path = Path(outcome["json_path"])
    md_path = Path(outcome["md_path"])
    assert json_path.exists()
    assert md_path.exists()
    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert data["prompt"] == "what is an api key"
    assert data["model_a"] == "model-a"
    assert data["model_b"] == "model-b"
    assert data["result_a"]["content"] == "answer from a"
    assert data["result_b"]["content"] == "answer from b"
    md = md_path.read_text(encoding="utf-8")
    assert "# Prompt Comparison" in md
    assert "what is an api key" in md
    assert "answer from a" in md
    assert "answer from b" in md
    assert "```" in md


def test_side_by_side_shows_both_labels():
    diff = side_by_side(
        "line one\nline two", "line one\nline three", left_label="A", right_label="B"
    )
    assert "A" in diff
    assert "B" in diff
    assert "line two" in diff
    assert "line three" in diff


def test_compare_requires_models():
    try:
        compare("hi")
    except ValueError:
        return
    raise AssertionError("expected ValueError when models are missing")
