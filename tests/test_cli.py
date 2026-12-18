import io
import pytest
from unittest.mock import patch

from prompt_compare.cli import main


def fake_outcome():
    return {
        "diff": "diff output here",
        "json_path": "/tmp/runs/run-1.json",
        "md_path": "/tmp/runs/run-1.md",
    }


def test_main_prints_diff_and_saved_paths(capsys):
    with patch("prompt_compare.cli.compare", return_value=fake_outcome()) as mock_compare:
        code = main(["what is ai", "--model-a", "model-a", "--model-b", "model-b"])
    assert code == 0
    out = capsys.readouterr().out
    assert "diff output here" in out
    assert "saved: /tmp/runs/run-1.json" in out
    assert "saved: /tmp/runs/run-1.md" in out
    assert mock_compare.call_args.kwargs["prompt"] == "what is ai"
    assert mock_compare.call_args.kwargs["model_a"] == "model-a"
    assert mock_compare.call_args.kwargs["model_b"] == "model-b"


def test_main_reads_stdin(capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("prompt from stdin\n"))
    with patch("prompt_compare.cli.compare", return_value=fake_outcome()) as mock_compare:
        code = main(["--model-a", "model-a", "--model-b", "model-b"])
    assert code == 0
    assert mock_compare.call_args.kwargs["prompt"] == "prompt from stdin\n"


def test_main_endpoint_error_returns_one(capsys):
    from prompt_compare.client import EndpointError

    with patch(
        "prompt_compare.cli.compare", side_effect=EndpointError("endpoint down")
    ):
        code = main(["hi", "--model-a", "a", "--model-b", "b"])
    assert code == 1
    err = capsys.readouterr().err
    assert "endpoint down" in err


def test_main_empty_prompt_exits():
    with pytest.raises(SystemExit) as exc_info:
        main(["", "--model-a", "a", "--model-b", "b"])
    assert exc_info.value.code == 2
