"""Pin both non-Codex harnesses to the authorized public Responses route."""

import asyncio
import fcntl
import json
import secrets
import threading
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Self

import httpx

from spatial_benchmark.evaluation.harness.responses import auth
from spatial_benchmark.evaluation.harness.session import Event, RouteUnavailable

MODEL = auth.MODEL
EFFORT = "high"
CONTEXT = 272_000
OUTPUT = 128_000
SETTINGS = {"effort": EFFORT, "store": False, "stream": True}
TOOL_NAMES = frozenset({"benchmark_run_python", "mcp__benchmark__run_python"})
MAX_BODY = 128 * 1024**2


class Plan:
    """The OAuth credential stays in the evaluator, outside child processes."""

    def __init__(self: Self) -> None:
        self.lock = threading.Lock()

    def token(self: Self) -> str:
        directory = auth.private_dir()
        path = directory / "plan.json"
        # OpenCode and DeepSeek can run in separate evaluator processes.
        with self.lock, (directory / "refresh.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                record = auth.load(path)
            except FileNotFoundError as error:
                raise RouteUnavailable(
                    "Authorize the benchmark ChatGPT client first."
                ) from error
            if time.time() >= record["expires_at"] - 120:
                with httpx.Client(
                    proxy=auth.proxy(), trust_env=False, timeout=30
                ) as client:
                    refreshed = auth.oauth_request(
                        client,
                        {
                            "grant_type": "refresh_token",
                            "client_id": record["client_id"],
                            "refresh_token": record["refresh_token"],
                            "resource": auth.RESOURCE,
                        },
                    )
                scope = refreshed.get("scope", " ".join(record["scopes"])).split()
                record.update(
                    access_token=refreshed["access_token"],
                    refresh_token=refreshed.get(
                        "refresh_token", record["refresh_token"]
                    ),
                    scopes=scope,
                    expires_at=time.time() + int(refreshed["expires_in"]),
                )
                if auth.REQUIRED_SCOPE not in scope:
                    raise RouteUnavailable(
                        "The refreshed credential lacks ChatGPT plan usage."
                    )
                auth.save(path, record)
            if auth.REQUIRED_SCOPE not in record["scopes"]:
                raise RouteUnavailable("The credential lacks ChatGPT plan usage.")
            return record["access_token"]

    def check(self: Self) -> None:
        try:
            with httpx.Client(
                proxy=auth.proxy(), trust_env=False, timeout=30
            ) as client:
                if not auth.model_visible(client, self.token()):
                    raise RouteUnavailable(f"The subscription does not list {MODEL}.")
        except (ValueError, KeyError, httpx.HTTPError) as error:
            raise RouteUnavailable(
                "The subscription model catalog could not be verified."
            ) from error


class Relay:
    def __init__(self: Self) -> None:
        self.address = ""
        self.key = secrets.token_urlsafe(32)
        self.allow_tool = True
        self.events: list[Event] = []


def request_body(body: Event, tools_enabled: bool) -> Event:
    if (
        body.get("model") != MODEL
        or (body.get("reasoning") or {}).get("effort") != EFFORT
    ):
        raise ValueError("The Responses request must pin GPT-5.6 Sol High.")
    if body.get("previous_response_id") or body.get("conversation"):
        raise ValueError("Subscription sessions must send client-side history.")
    result = body | {"store": False, "stream": True}
    result["include"] = sorted(
        set(result.get("include") or []) | {"reasoning.encrypted_content"}
    )
    tools = [
        item
        for item in result.get("tools") or []
        if item.get("type") == "function" and item.get("name") in TOOL_NAMES
    ]
    if tools_enabled and tools:
        result["tools"] = tools
    else:
        result.pop("tools", None)
        result.pop("tool_choice", None)
        result.pop("parallel_tool_calls", None)
    return result


@asynccontextmanager
async def serve(plan: Plan) -> AsyncIterator[Relay]:
    relay = Relay()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self: Self, *_: object) -> None:
            pass

        def do_POST(self: Self) -> None:
            if (
                self.path != "/v1/responses"
                or self.headers.get("Authorization") != f"Bearer {relay.key}"
            ):
                self.send_error(403)
                return
            try:
                length = int(self.headers["Content-Length"])
                if not 0 < length <= MAX_BODY:
                    raise ValueError(
                        "The request is larger than the evaluation relay accepts."
                    )
                payload = request_body(
                    json.loads(self.rfile.read(length)), relay.allow_tool
                )
                token = plan.token()
            except (KeyError, ValueError, OSError, RouteUnavailable, httpx.HTTPError):
                relay.events.append({"status": 403})
                self.send_error(403, "Benchmark model route or authorization rejected")
                return
            try:
                with (
                    httpx.Client(
                        proxy=auth.proxy(),
                        trust_env=False,
                        timeout=httpx.Timeout(None, connect=15),
                    ) as client,
                    client.stream(
                        "POST",
                        f"{auth.RESOURCE}/responses",
                        headers={"Authorization": f"Bearer {token}"},
                        json=payload,
                    ) as remote,
                ):
                    self.send_response(remote.status_code)
                    self.send_header(
                        "Content-Type",
                        remote.headers.get("Content-Type", "application/json"),
                    )
                    self.end_headers()
                    if not remote.is_success:
                        relay.events.append({"status": remote.status_code})
                        self.wfile.write(
                            json.dumps(
                                {
                                    "error": {
                                        "message": f"ChatGPT Responses HTTP {remote.status_code}",
                                        "type": "benchmark_route_error",
                                    }
                                }
                            ).encode()
                        )
                        return
                    allowed = {tool["name"] for tool in payload.get("tools", [])}
                    for line in remote.iter_lines():
                        if line.startswith("data:") and line[5:].strip() not in (
                            "",
                            "[DONE]",
                        ):
                            event = json.loads(line[5:].strip())
                            item = event.get("item") or {}
                            if (
                                item.get("type") == "function_call"
                                and item.get("name") not in allowed
                            ):
                                relay.events.append({"status": "unapproved_function"})
                                break
                            if event["type"] in (
                                "response.completed",
                                "response.failed",
                                "response.incomplete",
                            ):
                                response = event["response"]
                                relay.events.append(
                                    {
                                        "status": response.get("status"),
                                        "model": response.get("model"),
                                        "usage": response.get("usage"),
                                        "code": (response.get("error") or {}).get(
                                            "code"
                                        ),
                                    }
                                )
                        self.wfile.write(line.encode() + b"\n")
                        self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                return
            except (httpx.HTTPError, ValueError, KeyError):
                relay.events.append({"status": "stream_error"})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    relay.address = f"http://127.0.0.1:{server.server_port}/v1"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield relay
    finally:
        await asyncio.to_thread(server.shutdown)
        server.server_close()
