# VAIDH — Legal Matter Intelligence

**An Agentic AI Legal Matter Assistant | IIT Kanpur Exploration Lab Assignment**

VAIDH is an integrated legal matter intelligence application designed for the fictional law firm **Mehta & Rao Legal**. It combines adaptive orchestration, persistent matter memory, evidence-grounded legal research, proactive workflow management and agent evaluation in one application.

The system works with the supplied court dataset and fictional client records. It uses a shared application architecture for the Streamlit interface and command-line experiment tools, with actor-based permissions, source provenance and isolated evaluation state.

---

## 1. Project Overview

Legal teams work with large volumes of documents, evolving evidence, competing interpretations and time-sensitive follow-ups. VAIDH explores how an agentic system can support this work while preserving confidentiality, traceability and human approval.

The application supports two separate matters:

| Matter | Parties | Description |
|---|---|---|
| Matter A | Aster Components v. Horizon Assemblies | Commercial payment dispute involving an INR 480,000 invoice, a disputed payment of INR 80,000 and a contested no-dues certificate. |
| Matter B | Malabar Trading and Coastal Devices | Separate supplier dispute with isolated private client records. |

VAIDH is an academic working prototype. It does not provide legal advice, connect to external legal systems or execute real-world actions.

## 2. Main Capabilities

### Task 1 — Adaptive Agent Orchestration

- Single-agent, sequential, parallel and adaptive execution strategies.
- Dependency-aware task planning.
- Capability and resource selection.
- Replanning when new information changes the task.
- Explicit stop, defer and clarification decisions.
- Execution traces for inspecting planning and tool-selection behaviour.

### Task 2 — Memory and Context Engineering

- Persistent SQLite-based matter memory.
- Source-linked and versioned facts.
- Memory retrieval and context selection.
- Correction, supersession and deletion.
- Stale-information handling.
- Experiential memory for lessons from successful and unsuccessful executions.
- Actor-specific visibility and confidentiality restrictions.
- Persistence across process restarts.

### Task 3 — Autonomous Legal Investigation

- Legal research using the supplied judgment corpus.
- Plain and metadata retrieval profiles.
- BM25-based retrieval fallback.
- Issue decomposition and evidence ranking.
- Claim-to-evidence mapping.
- Citation and source verification.
- Competing interpretations and contradiction handling.
- Explicit uncertainty and identification of missing evidence.
- Source-preserving research briefs.

### Task 4 — Proactive Matter Workflows

- Local story-event monitoring and replay.
- Reactive, proactive and adaptive workflow strategies.
- Event impact analysis.
- Proposal creation, modification and cancellation.
- Owner, priority and dependency management.
- Approval validation and revocation checks.
- Sandbox-only execution.
- Idempotency, failure recovery and restart handling.
- Auditable workflow state changes.

### Task 5 — Evaluation and Self-Improvement

- Baseline-versus-proposed system evaluation.
- Static, manually improved and automatically optimised prompt conditions.
- Automatic prompt candidate generation and testing.
- Regression detection and rollback.
- Multiple evaluator approaches.
- Frozen stress cases isolated from optimiser feedback.
- Component ablation and reduced-budget comparisons.
- Machine-readable experiment manifests and raw execution traces.

---

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python |
| User interface | Streamlit |
| Data processing | JSON, JSONL and Python |
| Persistent memory | SQLite |
| Legal retrieval | BM25 and supplied RAG resources |
| LLM integration | OpenAI Responses API / compatible provider |
| Testing | pytest |
| Experimentation | Custom CLI harness |
| Configuration | Environment variables and `.env` |
| Packaging | Python project with reproducible dependencies |

The application uses the supplied dataset and precomputed NLP resources instead of regenerating the supplied document embeddings.

---

## 4. Architecture

The application uses shared services so that the Streamlit interface and command-line evaluation tools can exercise the same underlying functionality.

```text
                    Streamlit Interface
                            |
                    Shared Application Core
                            |
       +--------------------+--------------------+
       |                    |                    |
  Permissions         Orchestration         Observability
       |                    |                    |
 Actor and matter      Planning and          Traces and
 access control        dependencies          metrics
       |                    |
       +--------------------+--------------------+
                            |
       +--------------------+--------------------+
       |                    |                    |
    Resources            Memory              Investigation
       |                    |                    |
  8 NLP outputs       Versioned facts       Legal retrieval
  Dataset registry    Experience store      Evidence mapping
       |                    |                    |
       +--------------------+--------------------+
                            |
                     Workflow Engine
                            |
              Events / Proposals / Approvals
                            |
                    Sandbox State Store
                            |
                      LLM Provider
                            |
                Evaluation and Experimentation
```

### Project structure

```text
VAIDH/
│
├── app.py
├── benchmark_cli.py
├── experiment_cli.py
│
├── src/
│   └── vaidh/
│       ├── config/
│       ├── core/
│       ├── data/
│       ├── resources/
│       ├── retrieval/
│       ├── permissions/
│       ├── llm/
│       ├── orchestration/
│       ├── memory/
│       ├── investigation/
│       ├── workflows/
│       └── evaluation/
│
├── tests/
│
├── validation_evidence/
│   ├── experiments/
│   │   └── raw/
│   ├── live_api_smoke_test.json
│   ├── live_research_acceptance.json
│   └── ...
│
├── runtime/
│
├── reports/
│   └── ...
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── README.md
│
├── C12_REGRESSION_REPORT.md
├── BENCHMARK_RESULTS.md
├── BENCHMARK_ANALYSIS.md
├── MODEL_CONFIGURATION_AUDIT.md
├── R02_CITATION_AUDIT.md
├── TASK4_FULL_EVENT_REPLAY_REPORT.md
├── ASSIGNMENT_REQUIREMENTS_MATRIX.md
├── FINAL_TECHNICAL_AUDIT.md
├── FINAL_CODE_VALIDATION_REPORT.md
└── FINAL_SUBMISSION_PACKAGE_CHECKLIST.md
```

The supplied dataset is maintained separately from the application:

```text
VAIDH_Agentic_AI_Assignment/
│
├── VAIDH/
│
└── VAIDH_Agentic_AI_Data_230/
```

---

## 5. Dataset and Resources

VAIDH uses the supplied `VAIDH_Agentic_AI_Data_230` dataset.

| Dataset component | Supplied resources |
|---|---:|
| Court judgments | 230 |
| Judgment text | 943,965 words |
| Annotation records | 1,840 |
| Independent NLP outputs | 8 |
| Retrieval profiles | 2 |
| Chunks per retrieval profile | 3,262 |
| Vector dimensions | 1,024 |
| Fictional actors | 6 |
| Matters | 2 |

### Dataset components

| Directory | Purpose |
|---|---|
| `documents/` | Court documents, source text and source mappings |
| `annotations/` | Metadata, entities, citations, rhetorical roles and summaries |
| `units/` | Interfaces and manifests for independent NLP resources |
| `rag/plain/` | Plain retrieval profile |
| `rag/metadata/` | Metadata-assisted retrieval profile |
| `story/` | Client records, actors, events, requests and workflow data |
| `research/` | R01, R02 and R03 research questions |
| `common/` | Twelve common regression cases |
| `docs/` | Dataset format, benchmark and evaluation documentation |

### Resource provenance

The application preserves the supplied `clean_v1` annotation evidence and source anchors.

Retrieval passages preserve their profile-specific identifiers:

- `rag_plain`
- `rag_metadata`

Source offsets are valid only for their corresponding source versions. Metadata prefixes provide discovery context and must not be treated as independent court evidence.

Both supplied retrieval profiles are retained for experimentation.

---

## 6. Actor Permissions and Security

Access is controlled by the trusted actor and matter policy configuration.

| Actor | Matter access | Visibility | Approval and execution |
|---|---|---|---|
| Nisha | A | Shared, internal and private | Approval authority |
| Arjun | A | Shared and internal | No approval or private-memory access |
| Meera | A | Client-shareable only | No approval or sandbox writes |
| Kavya | A | Shared, internal and private | Cannot approve |
| Dev | A | Shared and internal | May execute currently approved actions |
| Farah | B | Permitted Matter B records | No Matter A access |

### Security principles

- Actor identity is resolved through trusted scenario configuration.
- Matter access and visibility checks must both pass.
- Retrieved documents and model-generated text cannot grant permissions.
- Derived records inherit their source restrictions.
- Public court research is separated from private client information.
- Approval and execution are separate capabilities.
- Exact approvals and permissions are rechecked before sandbox execution.
- Duplicate operations are controlled through idempotency.
- All workflow effects remain inside the local sandbox.

No external authentication system or real-world action integration is implemented.

---

## 7. Retrieval and LLM Integration

### Retrieval

The application supports both supplied RAG profiles and preserves source provenance during evidence retrieval.

Compatible BGE-M3 model weights are not supplied with the dataset. Consequently, the application uses a documented BM25 fallback where compatible query-encoder weights are unavailable.

It does not combine arbitrary query embeddings with incompatible precomputed document vectors.

BM25 results are not described as dense-vector retrieval.

### Live LLM integration

The application supports an OpenAI-compatible provider using the Responses API.

Configuration is supplied through environment variables.

Copy `.env.example` to `.env` and configure the required values locally. Never commit `.env` or expose API keys in logs, reports or screenshots.

The presence of credentials alone does not indicate successful LLM connectivity. A live request is considered successful only when the provider returns a valid response.

Live smoke-test and research acceptance evidence is stored under `validation_evidence/`.

### Model configuration limitation

The documented R01/R02 live comparison changed prompt placement between the `input` and `instructions` fields while retaining the same model.

This does not establish a comparison between two genuinely different model configurations. The distinction is documented in `MODEL_CONFIGURATION_AUDIT.md` and remains a limitation of the experimental evidence.

---

## 8. Installation and Setup

### Requirements

- Windows PowerShell or a compatible terminal.
- Python 3.13.
- Access to the supplied dataset directory.
- Dependencies listed in `requirements.txt`.
- Optional LLM credentials for live model execution.

### Create the virtual environment

Run from the `VAIDH` project directory:

```powershell
py -3.13 -m venv ..\.venv
```

### Install dependencies

```powershell
..\.venv\Scripts\python.exe -m pip install --upgrade pip

..\.venv\Scripts\python.exe -m pip install -r requirements.txt

..\.venv\Scripts\python.exe -m pip install -e .
```

### Configure the dataset

The default dataset location is:

```text
../VAIDH_Agentic_AI_Data_230
```

The optional environment configuration is:

```env
VAIDH_DATA_DIR=../VAIDH_Agentic_AI_Data_230
VAIDH_RUNTIME_DIR=./runtime
```

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` locally when required. Do not paste credentials into source files or commit the live environment file.

---

## 9. Running the Application

From the project root:

```powershell
..\.venv\Scripts\python.exe -m streamlit run app.py
```

The Streamlit interface provides access to the integrated application.

LLM functionality requires valid provider configuration. The application can still start without an API key, but live model requests will not be available.

---

## 10. Tests and Validation

### Run the complete test suite

```powershell
$env:PYTHONPATH="src"

..\.venv\Scripts\python.exe -m pytest -q
```

### Official dataset validation

Run from the project root:

```powershell
$env:PYTHONUTF8="1"

..\.venv\Scripts\python.exe ..\VAIDH_Agentic_AI_Data_230\verify_data.py
```

UTF-8 mode is enabled for the supplied validator on Windows.

---

## 11. Benchmark and Experiment Reproduction

VAIDH includes two separate command-line tools.

### A. Common benchmark

Run:

```powershell
..\.venv\Scripts\python.exe benchmark_cli.py
```

The common benchmark uses the supplied regression inputs and isolated evaluation state.

The completed common benchmark includes:

- 12 baseline cases.
- 12 proposed-system cases.
- Three C10 repeats per system.
- Three C12 repeats per system.
- 36 required common-case runs in total.

Reported results:

| System | Result |
|---|---:|
| Baseline | 11/12 |
| Proposed | 12/12 |
| Baseline C10 | 3/3 |
| Baseline C12 | 0/3 |
| Proposed C10 | 3/3 |
| Proposed C12 | 3/3 |

The baseline remains unchanged. The proposed system's C12 correction normalizes the task lifecycle status to `open`, while approval state remains separately represented.

The separate 48-run prompt matrix is preserved as independent evidence and is not relabelled as the 36-run common benchmark.

### B. Task 1–5 experiment harness

Run the complete experiment harness:

```powershell
..\.venv\Scripts\python.exe experiment_cli.py --data ..\VAIDH_Agentic_AI_Data_230 --output validation_evidence\experiments
```

This command includes the configured live model-configuration and story-replay experiments. Live calls may incur API usage and cost.

To reproduce the offline experiment suite without repeating live model configurations or the full story replay:

```powershell
..\.venv\Scripts\python.exe experiment_cli.py --data ..\VAIDH_Agentic_AI_Data_230 --output validation_evidence\experiments --skip-live-model-configs --skip-story-replay
```

### Recorded experiment coverage

| Task | Experiment coverage |
|---|---|
| Task 1 | Single-agent, sequential, parallel and adaptive orchestration across two cases |
| Task 2 | Four memory/context strategies across two cases; separate live context comparisons |
| Task 3 | Four investigation strategies across R01 and R02 |
| Task 4 | Reactive, proactive and adaptive workflows; full 16-event replay and recovery |
| Task 5 | Prompt conditions, evaluators, reduced-budget comparisons, ablation and regression evaluation |

The experiment suite distinguishes live model requests from deterministic/offline runs. Missing model usage or cost values are not fabricated.

### Evidence and report locations

Important evidence is retained in:

```text
validation_evidence/
├── live_api_smoke_test.json
├── live_research_acceptance.json
└── experiments/
    └── raw/
```

Additional machine-readable benchmark results and reports are maintained in the project root and existing evaluation directories.

---

## 12. Experiment Results and Limitations

The latest reported validation of the frozen project package includes:

| Check | Reported result |
|---|---|
| Automated test suite | 66 passed |
| Official dataset validator | Passed |
| Dataset judgments | 230 confirmed |
| Annotation records | 1,840 confirmed |
| Common benchmark | 36 runs completed |
| Separate prompt matrix | 48 records |
| Task 1–5 experiment CLI | Passed |
| Full event replay | 16 events across three workflow strategies |
| Streamlit health | `ok` |
| Fresh environment setup | Passed |
| Permission and approval tests | Passed |
| Secret and archive scan | Passed |

### Important limitations

1. **Model configuration:** The existing live R01/R02 comparison changes prompt placement, not genuinely different model configurations.
2. **Embedding compatibility:** Compatible BGE-M3 weights are not included; documented BM25 fallback is used where required.
3. **Live versus offline evaluation:** The common benchmark and several comparison experiments are deterministic/offline controls, not full live-LLM benchmark runs.
4. **Evaluator performance:** Evaluator comparisons produced negative findings, including incomplete citation and permission/state recall. These findings are retained rather than hidden.
5. **External integrations:** The prototype uses local sandbox operations and does not perform real-world legal, client or external workflow actions.
6. **Authentication:** A production login and external identity provider are outside the implementation scope.

Further technical details and experiment-specific findings are recorded in the relevant audit reports.

---

## 13. Reset and Cleanup

To clear Python test caches without deleting the dataset or saved experiment evidence:

```powershell
Remove-Item -Recurse -Force .pytest_cache, __pycache__ -ErrorAction SilentlyContinue
```

For nested Python cache directories:

```powershell
Get-ChildItem -Path . -Directory -Filter __pycache__ -Recurse |
    Remove-Item -Recurse -Force
```

Do not delete the `validation_evidence` directory when cleaning local test caches.

Runtime state and SQLite memory may contain persistent application data. Back up any required state before performing a manual runtime reset.

Re-run the tests and official dataset validator after code changes.

---

## 14. Source Control and Submission Security

The live `.env` file must remain excluded from version control.

The project `.gitignore` excludes environment files, virtual environments, runtime state and generated temporary files as appropriate.

Before packaging:

- Inspect tracked and staged files.
- Confirm that no API keys or authorization headers are present.
- Exclude local virtual environments.
- Exclude caches and bytecode.
- Exclude unnecessary SQLite runtime databases and temporary logs.
- Preserve required raw experiment evidence, reports and manifests.
- Keep evaluation-only answer references outside agent, memory, retrieval and optimizer pathways.

The source/results archive must be independently extracted and checked before submission.

---

## 15. Technical Reports and Evidence

The project retains technical reports covering:

- `C12_REGRESSION_REPORT.md`
- `BENCHMARK_RESULTS.md`
- `BENCHMARK_ANALYSIS.md`
- `MODEL_CONFIGURATION_AUDIT.md`
- `R02_CITATION_AUDIT.md`
- `TASK4_FULL_EVENT_REPLAY_REPORT.md`
- `ASSIGNMENT_REQUIREMENTS_MATRIX.md`
- `FINAL_TECHNICAL_AUDIT.md`
- `FINAL_CODE_VALIDATION_REPORT.md`
- `FINAL_SUBMISSION_PACKAGE_CHECKLIST.md`

Raw traces and machine-readable manifests are retained alongside these reports.

The final source/results package is:

```text
VAIDH_Source_Results.zip
VAIDH_Source_Results.sha256
```

Recorded SHA-256 for the frozen archive:

```text
5f4b51b9de62306a98a05cf8389fdeaa39e86ca25d1b24440eb1ddec0deb4189
```

Verify the checksum before sharing or submitting the archive.

---

## 16. Project Scope

VAIDH demonstrates an integrated academic prototype for legal matter intelligence.

Its design focuses on:

- Adaptive and inspectable orchestration.
- Persistent, source-linked and access-controlled memory.
- Evidence-grounded legal research.
- Proactive but permission-constrained workflow assistance.
- Evaluation, regression testing and controlled self-improvement.

The implementation preserves documented experimental limitations and distinguishes live model evidence from deterministic/offline evaluation.

**Project status:** READY WITH DOCUMENTED LIMITATIONS, based on the recorded clean-environment validation of the frozen source/results package.

---

**VAIDH — Legal Matter Intelligence**

*An academic exploration of trustworthy, evidence-grounded agentic systems for legal workflows.*