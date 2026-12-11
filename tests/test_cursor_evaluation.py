"""Cursor evaluation transport and answer receipts."""

import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.evaluation.harness.cursor.runner import (
    monthly_limit_reached,
    prompt_blocks,
    reported_usd,
)
from spatial_benchmark.evaluation.harness.cursor.acp import evaluate
from spatial_benchmark.evaluation.harness.cursor.compute import compute
from spatial_benchmark.evaluation.harness.cursor.headless import (
    evaluate as evaluate_headless,
)

MOCK_AGENT = """
import json, sys
def write(msg):
    print(json.dumps(msg), flush=True)
for line in sys.stdin:
    msg = json.loads(line)
    method = msg.get("method")
    if method == "initialize":
        result = {"agentCapabilities": {"promptCapabilities": {"image": True}}}
    elif method == "session/new":
        result = {"sessionId": "session", "models": {"currentModelId": "fixture-model"}}
    elif method == "session/prompt":
        assert msg["params"]["prompt"][0]["type"] == "image"
        for title, expected in (("`./compute`", "allow-once"), ("`./compute; ls`", "reject-once")):
            write({"id": 10, "method": "session/request_permission", "params": {
                "toolCall": {"title": title, "kind": "execute"},
                "options": [{"kind": "allow_once", "optionId": "allow-once"},
                            {"kind": "reject_once", "optionId": "reject-once"}],
            }})
            reply = json.loads(sys.stdin.readline())
            assert reply["result"]["outcome"]["optionId"] == expected
        updates = [
            {"sessionUpdate": "tool_call", "toolCallId": "1", "status": "pending"},
            {"sessionUpdate": "tool_call_update", "toolCallId": "1", "status": "completed"},
            {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "Reasoning."}},
            {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "\\n\\\\boxed{A, C}"}},
            {"sessionUpdate": "usage_update", "cost": {"amount": 0.03, "currency": "USD"}},
        ]
        for update in updates:
            write({"method": "session/update", "params": {"update": update}})
        result = {"stopReason": "end_turn"}
    else:
        raise AssertionError(method)
    write({"id": msg["id"], "result": result})
"""


class CursorEvaluationTest(unittest.IsolatedAsyncioTestCase):
    def test_monthly_usage_limit_reads_provider_stderr(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertFalse(monthly_limit_reached(root))

            (root / "stderr.log").write_text("An ordinary transport failure")
            self.assertFalse(monthly_limit_reached(root))

            (root / "fallback").mkdir()
            (root / "fallback" / "stderr.log").write_text(
                "ActionRequiredError: You've reached your monthly usage limit "
                "Request higher limits to continue using Cursor"
            )
            self.assertTrue(monthly_limit_reached(root))

    def test_original_image_order_and_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            names = ["second.png", "first.png"]
            for name in names:
                (directory / name).write_bytes(name.encode())
            item = {
                "images": [
                    {"path": name, "sha256": sha(name.encode())} for name in names
                ]
            }
            blocks = prompt_blocks(directory, item, "Question")
            self.assertEqual(
                [blocks[0]["text"], blocks[2]["text"]], ["Image 1", "Image 2"]
            )
            self.assertEqual([blocks[1]["type"], blocks[3]["type"]], ["image", "image"])
            (directory / names[0]).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Frozen image changed"):
                prompt_blocks(directory, item, "Question")

    async def test_aggregates_answer_tools_and_usage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            fixture = directory / "mock_agent.py"
            fixture.write_text(MOCK_AGENT)
            response = await evaluate(
                [sys.executable, str(fixture)],
                directory,
                str(directory),
                dict(os.environ),
                False,
                [{"type": "image"}],
                "fixture-model",
                5,
                directory,
                allow_compute=True,
            )
            self.assertEqual(response["answer"], "Reasoning.\n\\boxed{A, C}")
            self.assertEqual(
                response["tools"], [{"toolCallId": "1", "status": "completed"}]
            )
            self.assertEqual(response["stop_reason"], "end_turn")
            self.assertEqual(response["permission_requests"], 2)
            self.assertEqual(reported_usd(response["usage_events"]), 0.03)
            events = (directory / "events.jsonl").read_text().splitlines()
            self.assertEqual(json.loads(events[0])["id"], 1)
            self.assertIsNone(reported_usd([]))

    async def test_headless_receipt_preserves_usage(self) -> None:
        events = [
            {"type": "system", "subtype": "init", "model": "Fixture Medium"},
            {
                "type": "result",
                "subtype": "success",
                "result": r"\boxed{B}",
                "session_id": "fixture",
                "usage": {"inputTokens": 80, "outputTokens": 20, "cacheReadTokens": 40},
            },
        ]
        program = "print(" + repr("\n".join(map(json.dumps, events))) + ")"
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            response = await evaluate_headless(
                [sys.executable, "-c", program],
                directory,
                dict(os.environ),
                "Fixture Medium",
                5,
                directory,
            )
        self.assertEqual(response["usage"], events[-1]["usage"])
        self.assertEqual(response["answer"], r"\boxed{B}")

    async def test_local_compute_uses_the_case_deadline(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            tool = directory / "fixture-bwrap"
            tool.write_text(f"#!{sys.executable}\nimport time\ntime.sleep(60)\n")
            tool.chmod(0o700)
            deadline = asyncio.get_running_loop().time() + 0.1
            result = await compute(str(tool), directory, deadline)
        self.assertEqual(result["exit_code"], 1)
        self.assertEqual(result["stderr"], "Python timed out.\n")
