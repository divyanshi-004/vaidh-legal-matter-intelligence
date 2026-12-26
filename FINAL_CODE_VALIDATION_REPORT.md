# Final Code Validation Report

## Source code

- Shared `LegalResearchService` used by Streamlit and CLI.
- OpenAI Responses API integration.
- Dependency-aware orchestration with allowlisted capabilities.
- SQLite memory with provenance, correction and visibility support.
- Plain/metadata BM25 fallback retrieval.
- Citation validation against source text, offsets and SHA-256.
- Workflow approvals and idempotent sandbox execution.
- New Task 1-5 experiment CLI in `experiment_cli.py`.

## Test and validator status

Run after the experiment implementation:

- Full pytest suite: **66 passed**.
- Official dataset validator: **passed**, 230 judgments and 1,840 annotations.
- Streamlit health endpoint passed in prior final validation.
- 16-event Task 4 replay passed for reactive, proactive and adaptive, with one action row and duplicate prevention verified.
- Four live R01/R02 request-configurations passed API/model and citation validation.
- Original R02 full-context citation aggregation remains incomplete, with source text/offset/SHA records verified exactly.
- Citation-verification ablation: complete 6/6 verified vs disabled 0/6 verified on R01/R02.
- Task 2 live comparison is an API prompt-input arrangement only: no genuinely different model configuration was tested.

## Clean-room freeze validation

Validation performed 2026-12-27 from an isolated extraction of `VAIDH_Source_Results.zip`:

- Dependency installation in a fresh Python 3.13 virtual environment: passed.
- Complete pytest suite: 66 passed.
- Official supplied dataset validator: passed, 230 judgments and 1,840 annotations.
- Benchmark CLI: passed, 48 isolated records.
- Offline experiment CLI: passed for Task 1-5 with live configurations and full replay skipped.
- Streamlit startup: passed; `/_stcore/health` returned `ok`.
- Permission, approval, memory and recovery coverage: passed in pytest.
- Current archive audit: no `.env`, virtual environment, cache, bytecode, runtime SQLite or API-key entry found.
- Reproduction correction: `experiment_cli.py --skip-live-model-configs --skip-story-replay` now always initializes `task2_model_configs`.

## Honest limitation

The live R01/R02 comparison used the same model with the same memory, retrieval, actors and cases. It changed only placement of prompt text between `input` and the supported `instructions` field. It therefore does not satisfy a genuinely different model-configuration requirement. A separate model identifier or supported model parameter is required for that claim.

## Isolation

No application, tool, memory or optimizer path references `common/expected.json` or `research/reference_evidence.json`.

## Setup commands

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pip install -e .
$env:PYTHONUTF8="1"
.venv\Scripts\python.exe ..\VAIDH_Agentic_AI_Data_230\verify_data.py
.venv\Scripts\python.exe -m streamlit run app.py
```

Benchmark reproduction and experiment commands are in `README.md`.
