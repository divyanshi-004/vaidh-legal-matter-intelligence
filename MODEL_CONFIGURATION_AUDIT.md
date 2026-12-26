# Model Configuration Audit

## Comparison

The comparison used the same live model for R01 and R02.

- Model: `gpt-6-luna`
- Memory: fixed `selective_provenance` snapshot
- Retrieval: plain profile, BM25 fallback
- Actor/cases: R01/Kavya and R02/Arjun, Matter A
- Optional parameter difference: the `instructions` field
- No temperature or max-output parameters

## Limitation

`input_messages_only` and `instructions_field` differ only in where the same prompt text is placed in the OpenAI Responses API request. They do not change the model identifier, model weights, temperature, or any other model parameter.

Therefore, this is a prompt-input arrangement comparison, not a separate model-configuration comparison. It is not evidence that a genuinely different model configuration was tested. No separate supported model configuration can be claimed unless the endpoint is configured with a genuinely different supported model or model parameter.

## Configurations

1. `input_messages_only`: system and user content are sent in `input`; no `instructions` field.
2. `instructions_field`: the same input plus supported Responses API `instructions`.

## Results

| Case | Configuration | Input | Output | Total | Latency | Cost | Citation |
|---|---|---:|---:|---:|---:|---:|---|
| R01 | input_messages_only | 5169 | 3638 | 8807 | 31294.67 ms | `$0.00233590` | PASS |
| R01 | instructions_field | 5952 | 2851 | 8803 | 26744.73 ms | `$0.00202070` | PASS |
| R02 | input_messages_only | 5931 | 2508 | 8439 | 20075.36 ms | `$0.00184710` | PASS |
| R02 | instructions_field | 5772 | 3236 | 9008 | 27937.05 ms | `$0.00219520` | PASS |

Planning and synthesis request IDs are preserved in `validation_evidence/experiments/experiment_summary.json` and raw configuration records.
