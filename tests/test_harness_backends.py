"""Offline checks for the new harness transports and their isolation boundary."""

import asyncio
import base64
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import patch
from uuid import UUID

import httpx
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.evaluation.harness.codex.backend import (
    MODEL,
    AppServer,
    require_model,
    session,
)
from spatial_benchmark.evaluation.harness.codex.quota import active_limits
from spatial_benchmark.evaluation.harness.deepseek import backend as deepseek
from spatial_benchmark.evaluation.harness.opencode import ark, vllm
from spatial_benchmark.evaluation.harness.opencode import backend as opencode
from spatial_benchmark.evaluation.harness.protocol import FINAL_PROMPT
from spatial_benchmark.evaluation.harness.responses import auth, relay
from spatial_benchmark.evaluation.harness.scoring import score
from spatial_benchmark.evaluation.harness.session import explore, finalize
from spatial_benchmark.evaluation.harness.tools import PythonTool


class SubscriptionRouteTest(unittest.TestCase):
    def test_legacy_host_id_is_replaced_by_a_stable_uuid_urn(
        self: unittest.TestCase,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "host.json"
            auth.save(path, {"host_id": "gca-verify-legacy"})

            host_id = auth.host_identifier(path)

            self.assertTrue(host_id.startswith("urn:uuid:"))
            self.assertEqual(UUID(host_id).version, 4)
            self.assertEqual(auth.host_identifier(path), host_id)

    def test_harness_configs_pin_the_same_responses_model(
        self: unittest.TestCase,
    ) -> None:
        local = relay.Relay()
        local.address = "http://127.0.0.1:8080/v1"
        config = opencode.config(local.address, Path("/test.sock"), plan_relay=local)
        provider = config["providers"][opencode.RESPONSES]
        self.assertEqual(config["model"], f"{opencode.RESPONSES}/{relay.MODEL}")
        self.assertEqual(provider["body"]["reasoning"], {"effort": "high"})
        self.assertNotIn(local.key, str(config))
        profiles = {item["id"]: item for item in deepseek.profile(local)}
        dsh = profiles["llm-pi-ai"]["config"]["providers"][deepseek.PROVIDER]
        self.assertEqual(dsh["models"][0]["id"], relay.MODEL)
        self.assertEqual(dsh["reasoning"], "high")

    def test_deepseek_oversize_png_is_transported_without_pixel_changes(
        self: unittest.TestCase,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "original.png"
            original = Image.new("RGB", (32, 32), (60, 80, 100))
            original.save(path, compress_level=0)

            regular = deepseek.image_block(path)
            self.assertEqual(base64.b64decode(regular["data"]), path.read_bytes())
            with patch.object(deepseek, "ACP_INLINE_LIMIT", 1500):
                packed = deepseek.image_block(path)

            self.assertEqual(packed["mimeType"], "image/webp")
            with Image.open(BytesIO(base64.b64decode(packed["data"]))) as decoded:
                self.assertEqual(decoded.size, original.size)
                self.assertEqual(decoded.tobytes(), original.tobytes())

    def test_relay_admits_only_the_shared_tool_and_disables_it_for_fallback(
        self: unittest.TestCase,
    ) -> None:
        shared = {"type": "function", "name": "mcp__benchmark__run_python"}
        request = {
            "model": relay.MODEL,
            "reasoning": {"effort": "high"},
            "input": [{"role": "user", "content": "fixture"}],
            "tools": [shared, {"type": "web_search"}],
        }
        primary = relay.request_body(request, True)
        self.assertEqual(primary["tools"], [shared])
        self.assertFalse(primary["store"])
        self.assertEqual(primary["input"], request["input"])
        self.assertNotIn("tools", relay.request_body(request, False))
        with self.assertRaises(ValueError):
            relay.request_body(request | {"previous_response_id": "foreign"}, True)
        with self.assertRaises(ValueError):
            relay.request_body(request | {"reasoning": {"effort": "medium"}}, True)


CODEX_FIXTURE = r"""
import json
import sys

def send(value):
    print(json.dumps(value), flush=True)

def event(method, **params):
    send({"method": method, "params": {"threadId": "thread-fixture", **params}})

model, effort = sys.argv[1:]

for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    params = request["params"]
    method = request["method"]
    if method == "model/list":
        assert params["includeHidden"] is True
        result = {"data": [{
            "model": model, "inputModalities": ["text", "image"],
            "supportedReasoningEfforts": [{"reasoningEffort": effort}],
        }]}
    elif method == "thread/start":
        assert params["model"] == model
        assert params["config"]["model_reasoning_effort"] == effort
        assert params["allowProviderModelFallback"] is False
        assert params["dynamicTools"][0]["name"] == "run_python"
        result = {
            "thread": {"id": "thread-fixture"}, "modelProvider": "openai",
            "model": params["model"], "reasoningEffort": effort, "approvalPolicy": "never", "activePermissionProfile": {"id": "benchmark"},
        }
    elif method == "turn/start":
        assert params["threadId"] == "thread-fixture"
        assert params["model"] == model
        assert params["effort"] == effort
        content = params["input"]
        if len(content) == 1:
            assert content[0]["text"].startswith("The exploration budget has ended.")
            turn = "final"
        else:
            assert [item["type"] for item in content] == ["text", "localImage", "text", "localImage", "text"]
            assert content[2]["text"] == "Image 2"
            turn = "primary"
        result = {"turn": {"id": turn}}
    elif method == "turn/interrupt":
        assert params["turnId"] == "primary"
        result = {}
    else:
        assert method == "thread/unsubscribe", request
        result = {}
    send({"id": request["id"], "result": result})
    if method == "turn/interrupt":
        event("thread/tokenUsage/updated", turnId="primary", tokenUsage={"total": {"inputTokens": 25}})
        event("turn/completed", turn={"id": "primary", "status": "interrupted"})
    if method == "turn/start" and turn == "final":
        event("thread/tokenUsage/updated", turnId="final", tokenUsage={"total": {"inputTokens": 60}})
        event("item/completed", turnId="final", item={
            "type": "agentMessage", "text": "commentary", "phase": "commentary",
        })
        event("item/completed", turnId="final", item={
            "type": "agentMessage", "text": r"\boxed{B}", "phase": "final_answer",
        })
        event("turn/completed", turn={"id": "final", "status": "completed"})
"""


class HarnessBackendsTest(unittest.IsolatedAsyncioTestCase):
    async def test_codex_interrupts_then_uses_original_thread_and_token_deltas(
        self,
    ) -> None:
        model, effort = "gpt-6.2-sol", "high"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            process = await asyncio.create_subprocess_exec(
                sys.executable,
                "-c",
                CODEX_FIXTURE,
                model,
                effort,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
            )
            server = AppServer(process)
            try:
                await require_model(server, model, effort)
                deadline = asyncio.get_running_loop().time() + 0.5
                tool = PythonTool("unused", root, root, root, deadline)
                async with session(
                    server, root, tool, root, model=model, effort=effort
                ) as connection:
                    with self.assertRaisesRegex(TimeoutError, "Exploration ended"):
                        await explore(connection, "Question", [], deadline - 60)
                    turn, interrupted = await explore(
                        connection,
                        "Question",
                        [root / "01.png", root / "02.png"],
                        deadline,
                    )
                    self.assertIsNone(turn)
                    self.assertEqual(interrupted, "primary")
                    await tool.close()
                    primary, answer = await finalize(connection, interrupted)
            finally:
                await server.shutdown()

        self.assertEqual(primary.status, "interrupted")
        self.assertEqual(primary.usage["inputTokens"], 25)
        self.assertEqual(answer.answer, r"\boxed{B}")
        self.assertEqual(answer.usage["inputTokens"], 35)

    async def test_opencode_locks_qwen_and_switches_agent_for_same_session(
        self,
    ) -> None:
        sequence = []
        messages = []

        def handle(request: httpx.Request) -> httpx.Response:
            path = request.url.path
            sequence.append(path)
            if path == "/api/session/proof/prompt":
                from json import loads

                body = loads(request.content)
                turn = "primary" if body["files"] else "fallback"
                if turn == "primary":
                    self.assertEqual(
                        [file["name"] for file in body["files"]],
                        ["Image 1.png", "Image 2.png"],
                    )
                else:
                    self.assertEqual(body["text"], FINAL_PROMPT)
                messages.append({"id": turn, "type": "user"})
                if turn == "fallback":
                    messages.append(
                        {
                            "id": "assistant",
                            "model": opencode.MODEL | {"variant": "default"},
                            "type": "assistant",
                            "agent": opencode.FINAL,
                            "finish": "stop",
                            "content": [{"type": "text", "text": r"\boxed{A}"}],
                            "tokens": {"input": 10, "output": 2},
                        }
                    )
                return httpx.Response(200, json={"data": {"id": turn}})
            if path.endswith("/message"):
                self.assertEqual(request.url.params.get("order"), "asc")
                return httpx.Response(200, json={"data": messages, "cursor": {}})
            return httpx.Response(204)

        async with httpx.AsyncClient(
            base_url="http://127.0.0.1:11",
            transport=httpx.MockTransport(handle),
        ) as client:
            with tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                server = opencode.Server(client, "http://127.0.0.1:12/v1")
                connection = opencode.OpenCodeSession(server, "proof", root)
                initial = await connection.start(
                    "Question", [root / "01.png", root / "02.png"]
                )
                primary, answer = await finalize(connection, initial)
        self.assertEqual(primary.status, "interrupted")
        self.assertEqual(answer.answer, r"\boxed{A}")
        self.assertIn("/api/session/proof/interrupt", sequence)
        self.assertIn("/api/session/proof/agent", sequence)

    async def test_broker_restricts_paths_environment_network_and_cutoff(self) -> None:
        sandbox = shutil.which("bwrap")
        if not sandbox:
            self.skipTest("Bubblewrap is unavailable")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workspace = root / "workspace"
            (workspace / "images").mkdir(parents=True)
            (workspace / "images/01.png").write_bytes(b"public observation")
            private = root / "private.txt"
            private.write_text("private receipt")
            listener = await asyncio.start_server(
                lambda _, writer: writer.close(), "127.0.0.1", 0
            )
            assert listener.sockets
            port = listener.sockets[0].getsockname()[1]
            async with listener:
                deadline = asyncio.get_running_loop().time() + 5
                tool = PythonTool(sandbox, workspace, root, root, deadline)
                code = f"""
import os
import socket
from pathlib import Path
assert Path("images/01.png").read_bytes() == b"public observation"
assert not Path({str(private)!r}).exists()
assert "OPENAI_API_KEY" not in os.environ
assert socket.socket().connect_ex(("127.0.0.1", {port})) != 0
print("isolated")
"""
                first = await tool.call({"code": code, "output_png": ""})
                if "Operation not permitted" in first["text"] and first[
                    "text"
                ].startswith("bwrap:"):
                    self.skipTest("This host does not allow Bubblewrap namespaces")
                self.assertEqual(first, {"ok": True, "text": "isolated\n"})
                task = asyncio.create_task(
                    tool.call({"code": "import time; time.sleep(30)"})
                )
                await asyncio.sleep(0.04)
                await asyncio.wait_for(tool.close(), 2)
                self.assertTrue(task.cancelled())
                after = await tool.call({"code": "print('unexpected')"})
                self.assertEqual(
                    after, {"ok": False, "text": "Tools are closed for this turn."}
                )

    def test_opencode_unknown_tool_is_a_rejected_dispatch(self) -> None:
        part = {
            "type": "tool",
            "name": "missing_tool",
            "executed": False,
            "time": {"ran": 123},
            "state": {
                "status": "error",
                "error": {
                    "type": "tool.execution",
                    "message": 'No tool named "missing_tool" is currently available. '
                    "Please use a tool from the available tool list.",
                },
            },
        }
        self.assertFalse(opencode.tool_was_executed(part))
        self.assertTrue(opencode.tool_was_executed(part | {"executed": True}))
        self.assertTrue(
            opencode.tool_was_executed(part | {"state": {"status": "completed"}})
        )
        self.assertTrue(
            opencode.tool_was_executed(
                part | {"state": {"status": "error", "error": {"message": "Crashed"}}}
            )
        )
        cfg = opencode.config("http://127.0.0.1:18200/v1", Path("/tmp/tool.sock"), 1800)
        self.assertEqual(
            cfg["mcp"]["servers"]["benchmark"]["timeout"]["execution"], 1800000
        )

    def test_quota_and_loopback_settings(self) -> None:
        generic = {"usedPercent": 24}
        secondary = {"usedPercent": 15}
        limits = {
            "rateLimits": {"primary": {"usedPercent": 80}},
            "rateLimitsByLimitId": {
                "codex": {"primary": generic, "secondary": secondary}
            },
        }
        self.assertEqual(active_limits(limits), [generic, secondary])
        self.assertEqual(
            opencode.local_endpoint("http://127.0.0.1:8080/v1/"),
            "http://127.0.0.1:8080/v1",
        )
        with self.assertRaises(ValueError):
            opencode.local_endpoint("https://external.example/v1")
        config = opencode.config("http://127.0.0.1:8080/v1", Path("/tmp/tool.sock"))
        self.assertFalse(config["media"]["image"]["auto_resize"])
        self.assertIsNone(
            config["providers"][opencode.PROVIDER]["body"]["max_completion_tokens"]
        )

    def test_opencode_gemma_pins_multimodal_route_and_sampling(self) -> None:
        endpoint = "http://127.0.0.1:8080/v1"
        config = opencode.config(
            endpoint, Path("/tmp/tool.sock"), vllm_model=vllm.GEMMA
        )
        self.assertEqual(config["model"], f"{opencode.PROVIDER}/{vllm.GEMMA}")
        self.assertEqual(config["compaction"], {"auto": False})
        provider = config["providers"][opencode.PROVIDER]
        self.assertEqual(provider["settings"]["baseURL"], endpoint)
        self.assertEqual(set(provider["models"]), {vllm.GEMMA})
        model = provider["models"][vllm.GEMMA]
        self.assertEqual(model["capabilities"]["input"], ["text", "image"])
        self.assertTrue(model["capabilities"]["tools"])
        self.assertEqual(model["limit"], {"context": 65536, "output": 65536})
        root = "/cache/hub/models--google--gemma-4-31B-it/snapshots"
        self.assertTrue(
            vllm.checkpoint_matches(vllm.GEMMA, f"{root}/{vllm.GEMMA_REVISION}")
        )
        self.assertTrue(
            vllm.checkpoint_matches(vllm.GEMMA, f"/tmp/{vllm.GEMMA_CHECKPOINT}")
        )
        self.assertFalse(vllm.checkpoint_matches(vllm.GEMMA, f"{root}/other"))
        self.assertFalse(
            vllm.checkpoint_matches(vllm.GEMMA, f"/cache/{vllm.GEMMA_REVISION}")
        )
        self.assertEqual(
            provider["body"],
            {
                "seed": 11,
                "temperature": 1.0,
                "top_p": 0.95,
                "top_k": 64,
                "chat_template_kwargs": {"enable_thinking": True},
                "max_completion_tokens": None,
            },
        )

    def test_opencode_ark_keeps_model_settings_and_key_reference(self) -> None:
        config = opencode.config(ark.BASE_URL, Path("/tmp/tool.sock"))
        self.assertEqual(config["model"], f"{ark.PROVIDER}/{ark.MODEL}")
        self.assertNotIn("compaction", config)
        self.assertEqual(set(config["providers"]), {ark.PROVIDER})
        provider = config["providers"][ark.PROVIDER]
        self.assertEqual(provider["settings"]["apiKey"], f"{{env:{ark.CLIENT_KEY}}}")
        self.assertEqual(provider["body"], ark.settings())
        self.assertEqual(
            provider["models"][ark.MODEL]["capabilities"]["input"], ["text", "image"]
        )
        self.assertEqual(
            [
                p["resource"]
                for p in config["policies"]
                if p["action"] == "provider.use"
            ],
            ["*", ark.PROVIDER],
        )

        deepseek = opencode.config(
            ark.BASE_URL, Path("/tmp/tool.sock"), ark_model=ark.DEEPSEEK
        )
        self.assertEqual(deepseek["model"], f"{ark.PROVIDER}/{ark.DEEPSEEK}")
        route = deepseek["providers"][ark.PROVIDER]
        self.assertEqual(set(route["models"]), {ark.DEEPSEEK})
        self.assertEqual(route["models"][ark.DEEPSEEK]["limit"]["output"], 393216)
        self.assertEqual(route["body"], ark.settings())

        kimi = opencode.config(ark.BASE_URL, Path("/tmp/tool.sock"), ark_model=ark.KIMI)
        self.assertEqual(kimi["model"], f"{ark.PROVIDER}/{ark.KIMI}")
        route = kimi["providers"][ark.PROVIDER]
        self.assertEqual(set(route["models"]), {ark.KIMI})
        self.assertEqual(route["body"], {"reasoning_effort": "high"})

        doubao = opencode.config(
            ark.BASE_URL, Path("/tmp/tool.sock"), ark_model=ark.DOUBAO
        )
        self.assertEqual(doubao["model"], f"{ark.PROVIDER}/{ark.DOUBAO}")
        route = doubao["providers"][ark.PROVIDER]
        self.assertEqual(set(route["models"]), {ark.DOUBAO})
        self.assertEqual(
            route["package"], "@opencode/ai/providers/openai-compatible/responses"
        )
        self.assertEqual(route["body"]["reasoning"], {"effort": "high"})

    def test_prediction_lock_precedes_label_read(self) -> None:
        with tempfile.TemporaryDirectory() as temporary, redirect_stdout(StringIO()):
            root = Path(temporary)
            proof = root / "tmp-proof.json"
            receipt = root / "responses/001/result.json"
            receipt.parent.mkdir(parents=True)
            row = {
                "number": 1,
                "case_id": "fixture",
                "manifest_sha256": "manifest",
                "tier": "easy",
                "proof": str(proof),
                "proof_sha256": None,
            }
            write_json(
                root / "run.json",
                {
                    "provider": "codex",
                    "model": MODEL,
                    "resolved_model": MODEL,
                    "cases": [row],
                },
            )
            write_json(
                receipt,
                {
                    "case_id": "fixture",
                    "manifest_sha256": "manifest",
                    "model": MODEL,
                    "prediction": "A",
                    "status": "parsed",
                    "reported_usd": None,
                    "started_utc": "start",
                    "finished_utc": "end",
                    "seconds": 2,
                },
            )
            with self.assertRaises(FileNotFoundError):
                score(root)
            self.assertEqual(
                read_json(root / "prediction-lock.json")[0]["prediction"], "A"
            )

            write_json(
                proof,
                {
                    "case_id": "fixture",
                    "source_results": {"base": "conditional"},
                    "archived_answers": {"base": "A"},
                },
            )
            row["proof_sha256"] = sha(proof.read_bytes())
            write_json(
                root / "run.json",
                {
                    "provider": "codex",
                    "model": MODEL,
                    "resolved_model": MODEL,
                    "cases": [row],
                },
            )
            score(root)
            self.assertEqual(read_json(root / "scores.json")["intended_accuracy"], 1.0)
