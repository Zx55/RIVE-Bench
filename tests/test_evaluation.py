"""Check the boxed response contract and the direct Responses request."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Self
from unittest import TestCase
from unittest.mock import patch

import httpx

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.evaluation.answer import parse_boxed
from spatial_benchmark.evaluation.direct.responses import SOL, infer_sol


class EvaluationTests(TestCase):
    def test_boxed_response_uses_only_final_answer(self: Self) -> None:
        self.assertEqual(parse_boxed(r"\boxed{C}", "ABCD", multiple_select=False), "C")
        self.assertEqual(
            parse_boxed(
                "Earlier explanation with \\boxed{B}.\n\\[\n\\boxed{D, A}\n\\]",
                "ABCD",
                multiple_select=True,
            ),
            "AD",
        )

        invalid = [
            r"\boxed{A, A}",
            r"\boxed{E}",
            r"\boxed{AD}",
            r"\boxed{A} or \boxed{C}",
            r"\boxed{B}$",
            "C",
        ]
        for answer in invalid:
            with self.subTest(answer=answer):
                self.assertIsNone(parse_boxed(answer, "ABCD", multiple_select=True))
        self.assertIsNone(parse_boxed(r"\boxed{A, D}", "ABCD", multiple_select=False))

    def test_responses_receipt_uses_originals_and_no_tools(self: Self) -> None:
        payloads = []
        response = {
            "id": "resp_test",
            "model": SOL,
            "status": "completed",
            "output": [
                {
                    "type": "reasoning",
                    "summary": [{"type": "summary_text", "text": "A"}],
                },
                {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": r"\boxed{C}"}],
                },
            ],
            "usage": {"input_tokens": 50, "output_tokens": 12},
        }

        def reply(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/v1/responses")
            payloads.append(json.loads(request.content))
            event = {"type": "response.completed", "response": response}
            return httpx.Response(200, text=f"data: {json.dumps(event)}\n\n")

        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            raw_image = b"frozen png"
            (root / "01.png").write_bytes(raw_image)
            item = {
                "question": "Which marker?",
                "options": {letter: letter for letter in "ABCD"},
                "images": [{"path": "01.png", "sha256": sha(raw_image)}],
            }
            client = httpx.Client(transport=httpx.MockTransport(reply))
            with patch(
                "spatial_benchmark.evaluation.direct.responses.httpx.Client",
                return_value=client,
            ):
                result = infer_sol("test-token", root, item, root)

            self.assertEqual(result["answer"], r"\boxed{C}")
            self.assertTrue(result["accepted"])
            self.assertEqual(result["tools"], [])
            self.assertEqual(json.loads((root / "response.json").read_text()), response)

        (payload,) = payloads
        self.assertEqual(
            set(payload), {"model", "reasoning", "store", "stream", "input"}
        )
        self.assertEqual(payload["model"], SOL)
        self.assertEqual(payload["reasoning"], {"effort": "medium"})
        self.assertFalse(payload["store"])
        self.assertTrue(payload["stream"])
        content = payload["input"][0]["content"]
        self.assertEqual(
            [part["type"] for part in content],
            ["input_text", "input_image", "input_text"],
        )
        self.assertEqual(content[0]["text"], "Image 1")
        self.assertIn(r"\boxed{LETTER}", content[-1]["text"])
