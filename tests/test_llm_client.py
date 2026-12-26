from types import SimpleNamespace

import pytest

from vaidh.config.settings import Settings
from vaidh.core.exceptions import LLMConfigurationError, LLMProviderError
from vaidh.llm.client import OpenAICompatibleClient


def settings(api_key=None, base_url="https://example.invalid/v1", model="test-model"):
    return Settings(
        project_dir=Settings.from_env().project_dir,
        data_dir=Settings.from_env().data_dir,
        runtime_dir=Settings.from_env().runtime_dir,
        llm_provider="openai_compatible",
        llm_api_key=api_key,
        llm_base_url=base_url,
        llm_model=model,
        llm_temperature=0.1,
        llm_max_tokens=2048,
    )


def test_missing_credentials_handled_gracefully():
    client = OpenAICompatibleClient(settings(api_key=None))
    status = client.test_connection()
    assert status["configured"] is False
    assert status["status"] == "LLM not configured"


def test_mocked_success():
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content='{"ok": true}'))],
        usage=SimpleNamespace(prompt_tokens=3, completion_tokens=2, total_tokens=5),
        model="test-model",
    )
    provider = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=lambda **kwargs: response)
        )
    )
    client = OpenAICompatibleClient(settings(api_key="test-key"), provider_client=provider)
    result = client.complete_json("return json")
    assert result["provider_confirmed"] is True
    assert result["json"] == {"ok": True}
    assert result["usage"]["total_tokens"] == 5


def test_mocked_invalid_json():
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="not json"))],
        usage=None,
        model="test-model",
    )
    provider = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=lambda **kwargs: response)
        )
    )
    client = OpenAICompatibleClient(settings(api_key="test-key"), provider_client=provider)
    with pytest.raises(LLMProviderError, match="invalid JSON"):
        client.complete_json("return json")


def test_mocked_responses_api_success():
    response = SimpleNamespace(
        output_text='{"ok": true}',
        usage=SimpleNamespace(input_tokens=4, output_tokens=3, total_tokens=7),
        model="test-responses-model",
    )
    provider = SimpleNamespace(
        responses=SimpleNamespace(create=lambda **kwargs: response)
    )
    client = OpenAICompatibleClient(settings(api_key="test-key"), provider_client=provider)
    result = client.complete_json("return json")
    assert result["provider_confirmed"] is True
    assert result["json"] == {"ok": True}
    assert result["usage"]["prompt_tokens"] == 4
    assert result["usage"]["completion_tokens"] == 3


def test_responses_config_supports_instructions_without_other_parameters():
    captured = {}
    response = SimpleNamespace(
        output_text="OK",
        usage=SimpleNamespace(input_tokens=2, output_tokens=1, total_tokens=3),
        model="gpt-6-luna",
        id="resp_config",
    )

    def create(**kwargs):
        captured.update(kwargs)
        return response

    provider = SimpleNamespace(responses=SimpleNamespace(create=create))
    client = OpenAICompatibleClient(settings(api_key="test-key", model="gpt-6-luna"), provider_client=provider)
    result = client.complete_with_config(
        "Return OK.",
        "Planning test.",
        {
            "configuration_id": "instructions_field",
            "instructions": "Verify approval payload and source version.",
        },
    )
    assert captured["model"] == "gpt-6-luna"
    assert captured["instructions"] == "Verify approval payload and source version."
    assert "temperature" not in captured
    assert "max_output_tokens" not in captured
    assert result["request_id"] == "resp_config"
