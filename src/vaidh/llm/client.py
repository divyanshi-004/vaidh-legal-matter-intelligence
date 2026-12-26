import json
import time
from abc import ABC, abstractmethod
from typing import Any

from vaidh.config.settings import Settings
from vaidh.core.exceptions import LLMConfigurationError, LLMProviderError


class LLMClient(ABC):
    @abstractmethod
    def complete(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def complete_json(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def test_connection(self) -> dict[str, Any]:
        raise NotImplementedError


class OpenAICompatibleClient(LLMClient):
    def __init__(self, settings: Settings, provider_client: Any | None = None):
        self.settings = settings
        self._provider_client = provider_client

    def _client(self) -> Any:
        if self._provider_client is not None:
            return self._provider_client
        if not self.settings.llm_api_key:
            raise LLMConfigurationError(
                "LLM not configured: LLM_API_KEY is missing"
            )
        if not self.settings.llm_base_url:
            raise LLMConfigurationError(
                "LLM not configured: LLM_BASE_URL is missing"
            )
        if not self.settings.llm_model:
            raise LLMConfigurationError(
                "LLM not configured: LLM_MODEL is missing"
            )
        try:
            from openai import OpenAI
            return OpenAI(
                api_key=self.settings.llm_api_key,
                base_url=self.settings.llm_base_url,
                timeout=self.settings.llm_timeout_seconds,
            )
        except Exception as exc:
            raise LLMConfigurationError(f"Could not initialize OpenAI-compatible client: {exc}") from exc

    def _messages(self, prompt: str, system: str | None) -> list[dict[str, str]]:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return messages

    def complete(self, prompt: str, system: str | None = None) -> dict[str, Any]:
        client = self._client()
        started = time.perf_counter()
        try:
            if hasattr(client, "responses"):
                response_kwargs: dict[str, Any] = {
                    "model": self.settings.llm_model,
                    "input": prompt if not system else [
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                }
                response = client.responses.create(**response_kwargs)
            else:
                response = client.chat.completions.create(
                    model=self.settings.llm_model,
                    messages=self._messages(prompt, system),
                    temperature=self.settings.llm_temperature,
                    max_tokens=self.settings.llm_max_tokens,
                )
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            request_id = getattr(exc, "request_id", None)
            code = getattr(exc, "code", None)
            metadata = {
                "type": type(exc).__name__,
                "status_code": status_code,
                "request_id": request_id,
                "code": code,
            }
            raise LLMProviderError(
                f"LLM provider call failed: {json.dumps(metadata, sort_keys=True)}"
            ) from exc
        elapsed = (time.perf_counter() - started) * 1000
        try:
            content = getattr(response, "output_text", None)
            if not content and hasattr(response, "choices"):
                content = response.choices[0].message.content
            if not isinstance(content, str) or not content:
                raise LLMProviderError("LLM provider returned an empty or invalid text response")
        except LLMProviderError:
            raise
        except Exception as exc:
            raise LLMProviderError("LLM provider returned an invalid response structure") from exc
        usage = getattr(response, "usage", None)
        usage_data = None
        if usage is not None:
            prompt_tokens = getattr(usage, "prompt_tokens", None)
            completion_tokens = getattr(usage, "completion_tokens", None)
            if prompt_tokens is None:
                prompt_tokens = getattr(usage, "input_tokens", None)
            if completion_tokens is None:
                completion_tokens = getattr(usage, "output_tokens", None)
            usage_data = {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": getattr(usage, "total_tokens", None),
            }
        request_id = getattr(response, "id", None)
        return {
            "text": content,
            "usage": usage_data,
            "latency_ms": round(elapsed, 2),
            "model": getattr(response, "model", self.settings.llm_model),
            "provider_confirmed": True,
            "request_id": request_id,
        }

    def complete_with_config(
        self,
        prompt: str,
        system: str | None = None,
        request_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not request_config:
            return self.complete(prompt, system)
        client = self._client()
        started = time.perf_counter()
        response_kwargs: dict[str, Any] = {
            "model": self.settings.llm_model,
            "input": prompt if not system else [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }
        instructions = request_config.get("instructions")
        if request_config.get("configuration_id") == "instructions_field" and isinstance(instructions, str):
            response_kwargs["instructions"] = instructions
        try:
            response = client.responses.create(**response_kwargs)
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            request_id = getattr(exc, "request_id", None)
            code = getattr(exc, "code", None)
            metadata = {
                "type": type(exc).__name__,
                "status_code": status_code,
                "request_id": request_id,
                "code": code,
            }
            raise LLMProviderError(
                f"LLM provider call failed: {json.dumps(metadata, sort_keys=True)}"
            ) from exc
        elapsed = (time.perf_counter() - started) * 1000
        content = getattr(response, "output_text", None)
        if not isinstance(content, str) or not content:
            raise LLMProviderError("LLM provider returned an empty or invalid text response")
        usage = getattr(response, "usage", None)
        usage_data = None
        if usage is not None:
            usage_data = {
                "prompt_tokens": getattr(usage, "prompt_tokens", None)
                or getattr(usage, "input_tokens", None),
                "completion_tokens": getattr(usage, "completion_tokens", None)
                or getattr(usage, "output_tokens", None),
                "total_tokens": getattr(usage, "total_tokens", None),
            }
        return {
            "text": content,
            "usage": usage_data,
            "latency_ms": round(elapsed, 2),
            "model": getattr(response, "model", self.settings.llm_model),
            "provider_confirmed": True,
            "request_id": getattr(response, "id", None),
        }

    def complete_json(
        self,
        prompt: str,
        system: str | None = None,
        request_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        result = self.complete_with_config(
            prompt,
            system=(system or "") + "\nReturn only valid JSON. Do not include Markdown fences.",
            request_config=request_config,
        )
        try:
            parsed = json.loads(result["text"])
        except json.JSONDecodeError as exc:
            raise LLMProviderError("LLM provider returned invalid JSON") from exc
        if not isinstance(parsed, (dict, list)):
            raise LLMProviderError("Structured LLM response must be a JSON object or array")
        result["json"] = parsed
        return result

    def test_connection(self) -> dict[str, Any]:
        if not self.settings.llm_api_key:
            return {"configured": False, "confirmed": False, "status": "LLM not configured"}
        missing = []
        if not self.settings.llm_base_url:
            missing.append("LLM_BASE_URL")
        if not self.settings.llm_model:
            missing.append("LLM_MODEL")
        if missing:
            return {
                "configured": False,
                "confirmed": False,
                "status": f"Invalid configuration: missing {', '.join(missing)}",
            }
        started = time.perf_counter()
        try:
            client = self._client()
            if not hasattr(client, "responses"):
                return {
                    "configured": True,
                    "confirmed": False,
                    "status": "Provider does not expose the Responses API",
                }
            response = client.responses.create(
                model=self.settings.llm_model,
                input="Reply with OK.",
            )
            elapsed = (time.perf_counter() - started) * 1000
            content = getattr(response, "output_text", None)
            if not isinstance(content, str) or not content:
                return {
                    "configured": True,
                    "confirmed": False,
                    "status": "Provider returned an empty or invalid text response",
                    "latency_ms": round(elapsed, 2),
                }
            usage = getattr(response, "usage", None)
            usage_data = None
            if usage is not None:
                usage_data = {
                    "prompt_tokens": getattr(usage, "prompt_tokens", None)
                    or getattr(usage, "input_tokens", None),
                    "completion_tokens": getattr(usage, "completion_tokens", None)
                    or getattr(usage, "output_tokens", None),
                    "total_tokens": getattr(usage, "total_tokens", None),
                }
            return {
                "configured": True,
                "confirmed": True,
                "status": "Connection confirmed",
                "output_text": content,
                "model": getattr(response, "model", self.settings.llm_model),
                "latency_ms": round(elapsed, 2),
                "usage": usage_data,
                "request_id": getattr(response, "id", None),
            }
        except (LLMConfigurationError, LLMProviderError) as exc:
            return {"configured": True, "confirmed": False, "status": str(exc)}
        except Exception as exc:
            response_error = getattr(exc, "response", None)
            status_code = getattr(exc, "status_code", None)
            if status_code is None and response_error is not None:
                status_code = getattr(response_error, "status_code", None)
            error = getattr(exc, "error", None)
            code = getattr(exc, "code", None) or getattr(error, "code", None)
            message = getattr(exc, "message", None) or getattr(error, "message", None)
            param = getattr(exc, "param", None) or getattr(error, "param", None)
            request_id = getattr(exc, "request_id", None)
            if not isinstance(message, str) or not message:
                message = type(exc).__name__
            return {
                "configured": True,
                "confirmed": False,
                "status": "Live request failed",
                "http_status": status_code,
                "error_code": code,
                "error_message": message,
                "parameter": param,
                "request_id": request_id,
                "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            }
