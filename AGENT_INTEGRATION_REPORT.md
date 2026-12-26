# Agent Integration Report

## Research orchestration

- `LegalResearchService` performs request understanding.
- Structured plans are converted into validated `TaskStep` objects.
- `Orchestrator.execute_validated_plan` enforces the task budget, dependencies and allowlisted capabilities.
- Unsupported tools are rejected; arbitrary Python and shell execution are not registered or permitted.
- Independent retrieval tasks are represented in plans; the existing scheduler supports sequential and parallel execution.
- Insufficient evidence triggers a fallback retrieval replan.

## Retrieval and citations

- Plain and metadata profiles are supported.
- Arbitrary questions use labelled BM25 fallback.
- Source text, offsets, versions and SHA-256 are preserved.
- Every final evidence item is checked against its source profile chunk.

## Memory

- SQLite memory persists across service restarts.
- Research findings are stored with `validation_status=unverified`.
- Stored provenance includes document ID, source version, chunk ID, offsets and SHA-256.
- Matter and actor visibility restrictions are enforced.
- Private memory visibility is not included in public-research model context.
- Corrections and supersession remain available through the existing memory service.

## Remaining agentic services

- Permission matrix: unchanged and covered by automated tests.
- Proactive event delivery: duplicate delivery prevention remains covered.
- Approval workflows: Nisha-only Matter A approval remains covered.
- Sandbox execution: exact payload, actor eligibility, expiry and idempotency remain covered.
- No external consequential action is permitted in the legal research workflow.

## Regression evidence

- Full suite: `59 passed`.
- Permission, memory, workflow, retrieval, app smoke, LLM mock and orchestration tests passed.
