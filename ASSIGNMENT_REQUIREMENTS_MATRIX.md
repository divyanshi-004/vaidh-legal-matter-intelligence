# Assignment Requirements Matrix

## Implementation and evidence status

| Area | Status | Evidence |
|---|---|---|
| Modular application | PASS | Existing Streamlit/CLI, permissions, memory, retrieval, orchestration and workflows |
| Live Responses API smoke | PASS | `validation_evidence/live_api_smoke_test.json` |
| Live R01/R02/R03/arbitrary research | PASS | `validation_evidence/live_research_acceptance.json` |
| Task 1 orchestration approaches | PASS | `Task1_ORCHESTRATION_REPORT.md`; 8 offline runs |
| Task 1 live model comparison | PARTIAL | Existing live R01 planning evidence is reused; no four-way live Task 1 matrix |
| Task 2 four memory/context strategies | PARTIAL | 8 offline runs; four distinct implemented contexts; no live model transfer experiment |
| Task 2 model configuration comparison | PARTIAL / LIMITATION | Live R01/R02 compare prompt placement only (`input` versus supported `instructions`); model/memory/retrieval fixed, but no genuinely different model configuration was used |
| Task 3 investigation strategies | PARTIAL | 8 offline runs on R01/R02; no evaluator-only reference access |
| Task 3 live comparison | PARTIAL | Existing live R01-R03 evidence; no four-strategy live repeated comparison |
| Task 4 workflows | PASS | 6 sandbox recovery runs plus complete 16-event replay for all three strategies |
| Task 5 36-run benchmark | PASS | Official common protocol completed |
| Task 5 48-run prompt matrix | PARTIAL | Preserved 48 offline records; no complete live prompt optimization experiment |
| Task 5 evaluator comparison | PASS | Four frozen-trace evaluators with TP/FP/FN/TN and precision/recall |
| Task 5 component ablation | PASS | Citation-verification complete vs disabled on R01/R02 |
| Task 5 reduced budget | PASS | R01/R02 normal vs 2-passage retrieval with context, calls and latency |
| R02 original full-context citation | NOT VERIFIED | Nine evidence items resolve exactly; original aggregate false was caused by incomplete final revalidation, not source mismatch |
| Official dataset validation | PASS | 230 judgments, 1840 annotations, official validator passed |
| Full test suite | PASS | 62 tests passed |
| Evaluation-only isolation | PASS | Application and optimizer paths contain no forbidden reference-file access |

## Remaining decisions

- Live four-way orchestration, memory, investigation and workflow comparisons require additional API calls and should only run after the live cost/workload is explicitly accepted.
- No evaluation-only `common/expected.json` or `research/reference_evidence.json` data was used by the experiment harness.
