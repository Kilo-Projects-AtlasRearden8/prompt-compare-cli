import json
import urllib.error
import urllib.request


class EndpointError(Exception):
    pass


class EndpointResult:
    def __init__(self, model, endpoint, content, raw):
        self.model = model
        self.endpoint = endpoint
        self.content = content
        self.raw = raw

    def to_dict(self):
        return {
            "model": self.model,
            "endpoint": self.endpoint,
            "content": self.content,
            "raw": self.raw,
        }


def chat_completion(endpoint, model, prompt, timeout=60):
    url = endpoint.rstrip("/") + "/v1/chat/completions"
    payload = json.dumps(
        {"model": model, "messages": [{"role": "user", "content": prompt}]}
    ).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    request = urllib.request.Request(
        url, data=payload, headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise EndpointError("could not reach {}: {}".format(endpoint, exc)) from exc
    except OSError as exc:
        raise EndpointError("could not reach {}: {}".format(endpoint, exc)) from exc
    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        raise EndpointError(
            "invalid JSON from {}: {}".format(endpoint, body[:200])
        ) from exc
    content = ""
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        try:
            content = data["choices"][0].get("text", "")
        except (KeyError, IndexError, TypeError):
            content = ""
    if content is None:
        content = ""
    return EndpointResult(model=model, endpoint=endpoint, content=content, raw=data)
