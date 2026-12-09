"""Small standard-library client for a local Ollama daemon."""
from __future__ import annotations

import json
from http.client import IncompleteRead
from collections.abc import Callable
import math
import re
import socket
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaClientError(RuntimeError):
    """Base error for actionable local Ollama request failures."""


class OllamaUnavailableError(OllamaClientError):
    """The configured local daemon cannot be reached."""


class OllamaTimeoutError(OllamaUnavailableError):
    """An Ollama request exceeded its configured timeout."""


class OllamaModelError(OllamaClientError):
    """A requested model tag is not installed in Ollama."""


class OllamaHTTPError(OllamaClientError):
    """Ollama returned an unsuccessful HTTP status."""


class OllamaResponseError(OllamaClientError):
    """Ollama returned a malformed or incomplete response."""


class OllamaClient:
    """Call the local Ollama HTTP API without third-party dependencies.

    The client never starts the daemon and never downloads models. The default
    endpoint is the local Ollama service at ``127.0.0.1:11434``.
    """

    def __init__(self, base_url: str = "http://127.0.0.1:11434", timeout: float = 120):
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty HTTP URL")
        if not isinstance(timeout, (int, float)) or isinstance(timeout, bool):
            raise ValueError("timeout must be a finite positive number of seconds")
        try:
            timeout_value = float(timeout)
        except OverflowError as error:
            raise ValueError("timeout must be a finite positive number of seconds") from error
        if not math.isfinite(timeout_value) or timeout_value <= 0:
            raise ValueError("timeout must be a finite positive number of seconds")
        base_url = base_url.rstrip("/")
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must start with http:// or https://")
        self.base_url = base_url
        self.timeout = timeout_value

    def health_check(self) -> str:
        """Return the daemon version, or raise a typed actionable error."""
        response = self._request_json("GET", "/api/version")
        version = response.get("version")
        if not isinstance(version, str) or not version.strip():
            raise OllamaResponseError("Ollama /api/version response is missing a version string")
        return version

    def list_models(self) -> list[str]:
        """Return installed model tags, for example ``bge-m3:latest``."""
        response = self._request_json("GET", "/api/tags")
        models = response.get("models")
        if not isinstance(models, list):
            raise OllamaResponseError("Ollama /api/tags response is missing a models list")
        names: list[str] = []
        for index, model in enumerate(models):
            if not isinstance(model, dict):
                raise OllamaResponseError(f"Ollama /api/tags model {index} is not an object")
            name = model.get("name")
            if not isinstance(name, str) or not name.strip():
                raise OllamaResponseError(f"Ollama /api/tags model {index} is missing its name")
            names.append(name)
        return names

    def model_digest(self, name: str) -> str:
        models = self._request_json("GET", "/api/tags").get("models")
        if not isinstance(models, list):
            raise OllamaResponseError("Ollama did not return the model inventory")
        for item in models:
            if isinstance(item, dict) and item.get("name") == name:
                digest = item.get("digest")
                if isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest):
                    return digest
                raise OllamaResponseError(f"Invalid model digest for {name}")
        raise OllamaModelError(f"Missing Ollama model: {name}")

    def embed(self, model: str, texts: list[str]) -> list[list[float]]:
        """Embed a batch of texts using Ollama's non-streaming ``/api/embed`` API."""
        self._validate_model(model)
        if not isinstance(texts, list) or any(not isinstance(text, str) for text in texts):
            raise ValueError("texts must be a list of strings")
        if not texts:
            return []

        response = self._request_json("POST", "/api/embed", {
            "model": model,
            "input": texts,
        }, model=model)
        vectors = response.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            raise OllamaResponseError(
                "Ollama /api/embed response embedding count does not match the input batch"
            )
        normalized: list[list[float]] = []
        dimension: int | None = None
        for index, vector in enumerate(vectors):
            if (not isinstance(vector, list) or not vector
                    or any(type(value) not in (int, float) for value in vector)):
                raise OllamaResponseError(
                    f"Ollama /api/embed response vector {index} must be a non-empty list of finite numbers"
                )
            try:
                numeric_vector = [float(value) for value in vector]
            except (OverflowError, ValueError) as error:
                raise OllamaResponseError(
                    f"Ollama /api/embed response vector {index} must contain finite numbers"
                ) from error
            if any(not math.isfinite(value) for value in numeric_vector):
                raise OllamaResponseError(
                    f"Ollama /api/embed response vector {index} must contain finite numbers"
                )
            if dimension is None:
                dimension = len(numeric_vector)
            elif len(numeric_vector) != dimension:
                raise OllamaResponseError("Ollama /api/embed response vectors have inconsistent dimensions")
            normalized.append(numeric_vector)
        return normalized

    def chat(
        self,
        model: str,
        messages: list[dict[str, Any]],
        options: dict[str, Any] | None = None,
        *,
        on_text: Callable[[str], None] | None = None,
    ) -> str:
        """Return the complete answer, optionally emitting visible chunks as they arrive."""
        self._validate_model(model)
        if not isinstance(messages, list) or not messages or any(
            not isinstance(message, dict) for message in messages
        ):
            raise ValueError("messages must be a non-empty list of message objects")
        if options is not None and not isinstance(options, dict):
            raise ValueError("options must be an object when provided")

        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": on_text is not None,
        }
        if options is not None:
            payload["options"] = options
        response = self._request_json("POST", "/api/chat", payload, model=model, on_text=on_text)
        if response.get("done") is not True:
            raise OllamaResponseError("Ollama /api/chat response is incomplete; expected done=true")
        message = response.get("message")
        if not isinstance(message, dict) or message.get("role") != "assistant":
            raise OllamaResponseError("Ollama /api/chat response message must have the assistant role")
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise OllamaResponseError("Ollama /api/chat response is missing assistant message content")
        return content

    @staticmethod
    def _validate_model(model: str) -> None:
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model must be a non-empty Ollama model tag")

    def _request_json(
        self,
        method: str,
        endpoint: str,
        payload: dict[str, Any] | None = None,
        *,
        model: str | None = None,
        on_text: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        url = self.base_url + endpoint
        body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method=method,
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                if on_text is not None:
                    parts = []
                    for line in response:
                        try:
                            event = json.loads(line)
                        except (ValueError, UnicodeError):
                            raise OllamaResponseError("Ollama sent an invalid chat stream") from None
                        if not isinstance(event, dict) or "error" in event:
                            raise OllamaResponseError("Ollama chat stream failed")
                        message = event.get("message")
                        if not isinstance(message, dict) or message.get("role") != "assistant":
                            raise OllamaResponseError("Missing assistant message in chat stream")
                        piece = message.get("content")
                        if not isinstance(piece, str):
                            raise OllamaResponseError("Invalid content in chat stream")
                        if piece:
                            parts.append(piece)
                            on_text(piece)
                        if event.get("done") is True:
                            return {"done": True, "message": {"role": "assistant", "content": "".join(parts)}}
                    raise OllamaResponseError("Incomplete Ollama chat stream; expected done=true")
                raw = response.read()
        except IncompleteRead:
            raise OllamaResponseError(
                f"Ollama {endpoint} response was incomplete; retry the request and check local service stability."
            ) from None
        except HTTPError as error:
            try:
                detail = self._http_detail(error)
            finally:
                try:
                    error.close()
                except Exception:
                    # Cleanup failures must not replace the original sanitized typed error.
                    response_body = getattr(error, "fp", None)
                    try:
                        if response_body is not None:
                            response_body.close()
                    except Exception:
                        pass
            lowered = detail.casefold()
            if model and "model" in lowered and (
                "not found" in lowered or "does not exist" in lowered
            ):
                raise OllamaModelError(
                    f"Ollama model {model!r} is not installed; check `ollama list` "
                    f"or install the tag with `ollama pull {model}`."
                ) from None
            raise OllamaHTTPError(
                f"Ollama {endpoint} returned HTTP {error.code}; check daemon logs and request configuration."
            ) from None
        except (socket.timeout, TimeoutError):
            raise OllamaTimeoutError(
                f"Ollama {endpoint} request timed out after {self.timeout:g}s; "
                "check the local daemon/model load or increase the timeout."
            ) from None
        except URLError as error:
            if isinstance(error.reason, (socket.timeout, TimeoutError)):
                raise OllamaTimeoutError(
                    f"Ollama {endpoint} request timed out after {self.timeout:g}s; "
                    "check the local daemon/model load or increase the timeout."
                ) from None
            raise OllamaUnavailableError(
                "Cannot reach the local Ollama daemon; start it with `ollama serve` "
                "and verify the configured endpoint."
            ) from None
        except OSError as error:
            if isinstance(error, (socket.timeout, TimeoutError)):
                raise OllamaTimeoutError(
                    f"Ollama {endpoint} request timed out after {self.timeout:g}s; "
                    "check the local daemon/model load or increase the timeout."
                ) from None
            raise OllamaUnavailableError(
                "Cannot reach the local Ollama daemon; start it with `ollama serve` "
                "and verify the configured endpoint."
            ) from None

        try:
            value = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise OllamaResponseError(
                f"Ollama {endpoint} response is not valid JSON; check that the local service uses the Ollama API."
            ) from None
        if not isinstance(value, dict):
            raise OllamaResponseError(f"Ollama {endpoint} response must be a JSON object")
        return value

    @staticmethod
    def _http_detail(error: HTTPError) -> str:
        try:
            raw = error.read()
            value = json.loads(raw.decode("utf-8"))
            if isinstance(value, dict) and isinstance(value.get("error"), str):
                return value["error"][:400]
            return raw.decode("utf-8", errors="replace")[:400]
        except (IncompleteRead, OSError, UnicodeDecodeError, json.JSONDecodeError):
            return str(error.reason)[:400]
