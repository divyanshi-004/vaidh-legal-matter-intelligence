# Live LLM Test Report

## Configuration

- Configured model: `gpt-6-luna`
- OpenAI Python SDK: `3.76.1`
- Provider: `openai_compatible`
- API base URL configured: yes
- API key configured: no
- API method implemented: `client.responses.create(...)`
- Chat Completions compatibility: retained for compatible providers

## Official validation

Official model documentation identifies `gpt-6-luna` as a valid model ID and the Responses API as the supported request API. The implementation sends `model`, `input`, `temperature`, and `max_output_tokens`.

## Live smoke test

Not executed. A replacement API key was not supplied locally, so no live provider request was made.

## Failure safety

- Missing credentials return `offline_deterministic` with no live usage or request ID.
- Provider failures do not return a response labelled as live AI output.
- Safe error types are used; credentials are not included in application errors or reports.

## Usage and cost

- Prompt tokens: unavailable
- Completion tokens: unavailable
- Total tokens: unavailable
- Request ID: unavailable
- Measured latency: unavailable
- Cost: unavailable because no live usage or verified account pricing snapshot was returned
