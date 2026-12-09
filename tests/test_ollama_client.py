import json
from io import BytesIO
from http.client import IncompleteRead
import socket
import traceback
import unittest
from urllib.error import HTTPError, URLError
from unittest.mock import patch

from rag_study.ollama_client import (
    OllamaClient,
    OllamaHTTPError,
    OllamaModelError,
    OllamaResponseError,
    OllamaTimeoutError,
    OllamaUnavailableError,
)


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
        self.status = status

    def read(self):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class OllamaClientTests(unittest.TestCase):
    @patch("rag_study.ollama_client.urlopen")
    def test_stream_shows_visible_content_and_returns_full_answer(self, urlopen):
        events = [{"message": {"role": "assistant", "thinking": "internal", "content": ""}, "done": False},
                  {"message": {"role": "assistant", "content": "Xin "}, "done": False},
                  {"message": {"role": "assistant", "content": "chào"}, "done": True}]
        urlopen.return_value = BytesIO(b"\n".join(json.dumps(e).encode() for e in events))
        pieces = []
        result = self.client.chat("qwen3:4b", [{"role": "user", "content": "?"}], on_text=pieces.append)
        self.assertEqual(pieces, ["Xin ", "chào"])
        self.assertEqual(result, "Xin chào")
        self.assertIs(json.loads(urlopen.call_args.args[0].data)["stream"], True)

    @patch("rag_study.ollama_client.urlopen")
    def test_stream_rejects_interrupted_answer(self, urlopen):
        urlopen.return_value = BytesIO(b'{"message":{"role":"assistant","content":"part"},"done":false}\n')
        with self.assertRaisesRegex(OllamaResponseError, "done=true"):
            self.client.chat("qwen3:4b", [{"role": "user", "content": "?"}], on_text=lambda s: None)

    def setUp(self):
        self.client = OllamaClient(base_url="http://127.0.0.1:11434", timeout=3)

    @patch("rag_study.ollama_client.urlopen")
    def test_embed_posts_batch_and_returns_vectors(self, urlopen):
        urlopen.return_value = FakeResponse({"model": "bge-m3:latest", "embeddings": [[0.1, 0.2], [0.3, 0.4]]})

        result = self.client.embed("bge-m3:latest", ["xin chào", "RAG"])

        self.assertEqual(result, [[0.1, 0.2], [0.3, 0.4]])
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/embed")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(json.loads(request.data), {"model": "bge-m3:latest", "input": ["xin chào", "RAG"]})
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 3)

    @patch("rag_study.ollama_client.urlopen")
    def test_empty_embedding_batch_returns_without_http_call(self, urlopen):
        self.assertEqual(self.client.embed("bge-m3:latest", []), [])
        urlopen.assert_not_called()

    @patch("rag_study.ollama_client.urlopen")
    def test_chat_posts_non_streaming_messages_and_returns_content(self, urlopen):
        urlopen.return_value = FakeResponse({
            "model": "qwen3:4b",
            "message": {"role": "assistant", "content": "Xin chào."},
            "done": True,
        })
        messages = [{"role": "user", "content": "Chào."}]

        result = self.client.chat("qwen3:4b", messages, {"temperature": 0})

        self.assertEqual(result, "Xin chào.")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(json.loads(request.data), {
            "model": "qwen3:4b", "messages": messages,
            "options": {"temperature": 0}, "stream": False,
        })

    @patch("rag_study.ollama_client.urlopen")
    def test_chat_rejects_partial_non_done_response(self, urlopen):
        urlopen.return_value = FakeResponse({
            "model": "qwen3:4b",
            "message": {"role": "assistant", "content": "partial"},
            "done": False,
        })

        with self.assertRaisesRegex(OllamaResponseError, "done=true"):
            self.client.chat("qwen3:4b", [{"role": "user", "content": "Hi"}])

    @patch("rag_study.ollama_client.urlopen")
    def test_chat_rejects_non_assistant_message_role(self, urlopen):
        urlopen.return_value = FakeResponse({
            "model": "qwen3:4b",
            "message": {"role": "tool", "content": "not an answer"},
            "done": True,
        })

        with self.assertRaisesRegex(OllamaResponseError, "assistant role"):
            self.client.chat("qwen3:4b", [{"role": "user", "content": "Hi"}])

    @patch("rag_study.ollama_client.urlopen")
    def test_health_check_and_model_list_use_local_metadata_endpoints(self, urlopen):
        urlopen.side_effect = [
            FakeResponse({"version": "0.5.7"}),
            FakeResponse({"models": [{"name": "bge-m3:latest"}, {"name": "qwen3:4b"}]}),
        ]

        self.assertEqual(self.client.health_check(), "0.5.7")
        self.assertEqual(self.client.list_models(), ["bge-m3:latest", "qwen3:4b"])
        self.assertEqual([call.args[0].full_url for call in urlopen.call_args_list], [
            "http://127.0.0.1:11434/api/version",
            "http://127.0.0.1:11434/api/tags",
        ])

    @patch("rag_study.ollama_client.urlopen")
    def test_malformed_embedding_response_has_typed_actionable_error(self, urlopen):
        urlopen.return_value = FakeResponse({"model": "bge-m3:latest", "embeddings": [[0.1]]})

        with self.assertRaisesRegex(OllamaResponseError, "embedding count"):
            self.client.embed("bge-m3:latest", ["one", "two"])

    @patch("rag_study.ollama_client.urlopen")
    def test_missing_model_response_has_typed_actionable_error(self, urlopen):
        error = HTTPError("http://127.0.0.1:11434/api/embed", 404, "Not Found", {}, None)
        error.read = lambda: b'{"error":"model \'bge-m3:latest\' not found, try pulling it first"}'
        urlopen.side_effect = error

        with self.assertRaisesRegex(OllamaModelError, "bge-m3:latest.*ollama pull"):
            self.client.embed("bge-m3:latest", ["one"])

    @patch("rag_study.ollama_client.urlopen")
    def test_other_http_errors_are_typed_and_report_status(self, urlopen):
        error = HTTPError("http://127.0.0.1:11434/api/chat", 500, "Internal Server Error", {}, None)
        error.read = lambda: b'{"error":"temporary failure"}'
        urlopen.side_effect = error

        with self.assertRaisesRegex(OllamaHTTPError, "HTTP 500"):
            self.client.chat("qwen3:4b", [{"role": "user", "content": "Hi"}])

    def test_timeout_must_be_finite_and_positive(self):
        for timeout in (float("inf"), float("-inf"), float("nan"), 0, -1, 10 ** 400):
            with self.subTest(timeout=repr(timeout)):
                with self.assertRaises(ValueError):
                    OllamaClient(timeout=timeout)

    @patch("rag_study.ollama_client.urlopen")
    def test_embedding_integer_that_overflows_float_is_a_typed_response_error(self, urlopen):
        urlopen.return_value = FakeResponse({"embeddings": [[10 ** 400]]})

        with self.assertRaisesRegex(OllamaResponseError, "finite numbers"):
            self.client.embed("bge-m3:latest", ["one"])

    @patch("rag_study.ollama_client.urlopen")
    def test_timeout_has_typed_actionable_error(self, urlopen):
        urlopen.side_effect = socket.timeout("timed out")

        with self.assertRaisesRegex(OllamaTimeoutError, "timeout"):
            self.client.health_check()

    @patch("rag_study.ollama_client.urlopen")
    def test_unavailable_daemon_has_typed_actionable_error(self, urlopen):
        urlopen.side_effect = URLError(ConnectionRefusedError("connection refused"))

        with self.assertRaisesRegex(OllamaUnavailableError, "ollama serve"):
            self.client.list_models()

    @patch("rag_study.ollama_client.urlopen")
    def test_incomplete_http_body_is_a_typed_retryable_response_error(self, urlopen):
        class PartialResponse(FakeResponse):
            def read(self):
                raise IncompleteRead(b'{"version":')

        urlopen.return_value = PartialResponse({})

        with self.assertRaisesRegex(OllamaResponseError, "incomplete.*retry"):
            self.client.health_check()

    @patch("rag_study.ollama_client.urlopen")
    def test_transport_errors_do_not_expose_base_url_credentials(self, urlopen):
        urlopen.side_effect = URLError("transport reason sentinel")
        client = OllamaClient(
            base_url="http://credential-user-sentinel:credential-pass-sentinel@127.0.0.1:11434",
            timeout=3,
        )

        with self.assertRaises(OllamaUnavailableError) as caught:
            client.list_models()

        rendered = "".join(traceback.format_exception(caught.exception))
        self.assertIn("ollama serve", str(caught.exception))
        self.assertNotIn("credential-user-sentinel", rendered)
        self.assertNotIn("credential-pass-sentinel", rendered)
        self.assertNotIn("transport reason sentinel", rendered)

    @patch("rag_study.ollama_client.urlopen")
    def test_http_error_response_body_is_closed_after_sanitized_error(self, urlopen):
        body = BytesIO(b'{"error":"private-response-body-sentinel"}')
        error = HTTPError("http://127.0.0.1:11434/api/chat", 500,
                          "Internal Server Error", {}, body)
        urlopen.side_effect = error

        with self.assertRaises(OllamaHTTPError) as caught:
            self.client.chat("qwen3:4b", [{"role": "user", "content": "Hi"}])

        self.assertTrue(body.closed)
        self.assertIn("HTTP 500", str(caught.exception))
        self.assertNotIn("private-response-body-sentinel", str(caught.exception))
        self.assertNotIn("127.0.0.1:11434", str(caught.exception))

    @patch("rag_study.ollama_client.urlopen")
    def test_http_error_close_exception_does_not_replace_sanitized_http_error(self, urlopen):
        body_secret = "private-body-close-secret"
        url_secret = "credential-close-secret"
        close_secret = "close-failure-secret"
        body = BytesIO(body_secret.encode("utf-8"))

        class CloseFailureHTTPError(HTTPError):
            def close(self):
                super().close()
                raise RuntimeError(close_secret)

        error = CloseFailureHTTPError(
            f"http://{url_secret}:password@127.0.0.1:11434/api/chat",
            500, "Internal Server Error", {}, body,
        )
        urlopen.side_effect = error

        with self.assertRaises(OllamaHTTPError) as caught:
            self.client.chat("qwen3:4b", [{"role": "user", "content": "Hi"}])

        rendered = "".join(traceback.format_exception(caught.exception))
        self.assertIn("HTTP 500", str(caught.exception))
        self.assertTrue(body.closed)
        for secret in (body_secret, url_secret, "password", close_secret):
            self.assertNotIn(secret, rendered)

    @patch("rag_study.ollama_client.urlopen")
    def test_http_errors_keep_status_without_echoing_server_body(self, urlopen):
        error = HTTPError("http://127.0.0.1:11434/api/chat", 500, "Internal Server Error", {}, None)
        error.read = lambda: b'{"error":"server-body-secret-sentinel"}'
        urlopen.side_effect = error

        with self.assertRaises(OllamaHTTPError) as caught:
            self.client.chat("qwen3:4b", [{"role": "user", "content": "Hi"}])

        rendered = "".join(traceback.format_exception(caught.exception))
        self.assertIn("HTTP 500", str(caught.exception))
        self.assertNotIn("server-body-secret-sentinel", rendered)

    @patch("rag_study.ollama_client.urlopen")
    def test_invalid_json_response_has_typed_error(self, urlopen):
        urlopen.return_value = FakeResponse(b"not-json")

        with self.assertRaisesRegex(OllamaResponseError, "valid JSON"):
            self.client.health_check()


if __name__ == "__main__":
    unittest.main()
