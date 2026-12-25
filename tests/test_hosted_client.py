"""API key handling and rate limiting for hosted endpoints, against a local stub. No model needed."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import run_known_states  # noqa: F401  (puts the repository root on sys.path)
from sim.harness.llm_client import OpenAICompatibleLLMClient, RateLimiter
from sim.harness.parser import LLMConfig

CFG = LLMConfig(provider="local", endpoint_profile="standard", name="m", version_policy="pinned",
                max_tokens=8, temperature=0.0, top_p=1.0)
OK = (200, {})


@pytest.fixture
def stub():
    """Serves the queued (status, headers) replies in order, then 200s, and records each request."""
    seen, replies = [], []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, dict(self.headers), body))
            status, headers = replies.pop(0) if replies else OK
            data = json.dumps({"model": "m", "choices": [{"message": {"content": "ok"}}]}).encode()
            self.send_response(status)
            for k, v in headers.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/v1", seen, replies
    server.shutdown()
    server.server_close()


@pytest.fixture
def sleeps(monkeypatch):
    calls = []
    monkeypatch.setattr("sim.harness.llm_client.time.sleep", calls.append)
    return calls


def test_no_key_sends_no_authorization_header(stub):
    url, seen, _ = stub
    assert OpenAICompatibleLLMClient(url, CFG)("s", "u").text == "ok"
    assert "Authorization" not in seen[0][1]


def test_key_is_sent_as_bearer_and_not_in_the_body(stub):
    url, seen, _ = stub
    OpenAICompatibleLLMClient(url, CFG, api_key="k123")("s", "u")
    assert seen[0][1]["Authorization"] == "Bearer k123"
    assert "k123" not in json.dumps(seen[0][2])


def test_key_is_refused_over_plain_http_to_a_remote_host():
    with pytest.raises(ValueError):
        OpenAICompatibleLLMClient("http://example.com/v1", CFG, api_key="k123")


def test_key_does_not_follow_a_redirect(stub):
    url, seen, replies = stub
    replies.append((302, {"Location": url + "/elsewhere"}))
    with pytest.raises(Exception, match="302"):
        OpenAICompatibleLLMClient(url, CFG, api_key="k123")("s", "u")
    assert len(seen) == 1


def test_429_waits_for_retry_after_then_succeeds(stub, sleeps):
    url, seen, replies = stub
    replies.extend([(429, {"Retry-After": "7"}), (503, {})])
    assert OpenAICompatibleLLMClient(url, CFG, api_key="k")("s", "u").text == "ok"
    assert len(seen) == 3
    assert sleeps == [7.0, 10.0]


def test_401_is_not_retried(stub, sleeps):
    url, seen, replies = stub
    replies.append((401, {}))
    with pytest.raises(Exception, match="401"):
        OpenAICompatibleLLMClient(url, CFG, api_key="k")("s", "u")
    assert len(seen) == 1 and sleeps == []


def test_local_client_does_not_retry_429(stub, sleeps):
    url, seen, replies = stub
    replies.append((429, {}))
    with pytest.raises(Exception, match="429"):
        OpenAICompatibleLLMClient(url, CFG)("s", "u")
    assert len(seen) == 1 and sleeps == []


def test_limiter_spaces_calls_and_penalty_delays_the_next():
    now, slept = [100.0], []

    def sleep(s):
        slept.append(s)
        now[0] += s

    limiter = RateLimiter(30, clock=lambda: now[0], sleep=sleep)
    for _ in range(3):
        limiter.wait()
    assert slept == [2.0, 2.0]
    limiter.penalize(20)
    limiter.wait()
    assert slept[-1] == 20.0
