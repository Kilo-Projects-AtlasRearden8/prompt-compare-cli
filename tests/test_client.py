import json
from unittest.mock import MagicMock, patch

from prompt_compare.client import EndpointError, chat_completion


def fake_response(payload):
    mock = MagicMock()
    mock.read.return_value = json.dumps(payload).encode("utf-8")
    mock.status = 200
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False
    return mock


def test_chat_completion_sends_request_and_parses_content():
    payload = {
        "model": "llama3.2",
        "choices": [{"message": {"role": "assistant", "content": "hello world"}}],
    }
    with patch(
        "prompt_compare.client.urllib.request.urlopen",
        return_value=fake_response(payload),
    ) as mock_open:
        result = chat_completion("http://example.test:11434", "llama3.2", "what is ai")
    request = mock_open.call_args[0][0]
    assert request.method == "POST"
    assert request.full_url == "http://example.test:11434/v1/chat/completions"
    headers = dict(request.header_items())
    assert {k.lower(): v for k, v in headers.items()}["content-type"] == "application/json"
    body = json.loads(request.data.decode("utf-8"))
    assert body["model"] == "llama3.2"
    assert body["messages"][0] == {"role": "user", "content": "what is ai"}
    assert result.model == "llama3.2"
    assert result.endpoint == "http://example.test:11434"
    assert result.content == "hello world"
    assert result.raw == payload


def test_chat_completion_falls_back_to_text():
    payload = {"choices": [{"text": "plain text answer"}]}
    with patch(
        "prompt_compare.client.urllib.request.urlopen",
        return_value=fake_response(payload),
    ):
        result = chat_completion("http://example.test:11434", "model", "hi")
    assert result.content == "plain text answer"


def test_chat_completion_connection_error():
    import urllib.error

    with patch(
        "prompt_compare.client.urllib.request.urlopen",
        side_effect=urllib.error.URLError("connection refused"),
    ):
        try:
            chat_completion("http://example.test:11434", "model", "hi")
        except EndpointError:
            return
    raise AssertionError("expected EndpointError")


def test_chat_completion_invalid_json():
    mock = MagicMock()
    mock.read.return_value = b"{not valid json"
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False
    with patch(
        "prompt_compare.client.urllib.request.urlopen", return_value=mock
    ):
        try:
            chat_completion("http://example.test:11434", "model", "hi")
        except EndpointError:
            return
    raise AssertionError("expected EndpointError")
