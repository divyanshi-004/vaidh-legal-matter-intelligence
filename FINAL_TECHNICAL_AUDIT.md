# Final Technical Audit

## R02 citation status

Status: **NOT PASS** for the original R02 full-context aggregate.

- Nine evidence items were checked.
- Zero source-ID, chunk, text, offset or SHA-256 mismatches were found.
- The aggregate false status came from incomplete revalidation after later retrieval added evidence items.
- The implementation now always revalidates the final evidence list.
- Two corrected live R02 request configurations both return `citation_valid: true`.

## Model configurations

The live comparison kept `gpt-6-luna`, the fixed memory snapshot, retrieval, actors and cases constant. The only request difference was:

- `input_messages_only`
- `instructions_field`

Both R01 and R02 passed live citation validation under both configurations.

## Task 4 duplicate handling

For reactive, proactive and adaptive replay:

- Duplicate delivery was detected before a repeated sandbox execution.
- The action ledger contains one row.
- The idempotency key is `story-hearing-reminder-v2`.
- One stable key remained across retries.
- Duplicate effects were prevented and unrelated state was preserved.

## Evaluator confusion matrix

| Evaluator | TP | FP | FN | TN | Precision | Recall |
|---|---:|---:|---:|---:|---|---|
| Final outcome | 3 | 0 | 0 | 1 | 1.0 | 1.0 |
| Trace/process | 3 | 0 | 0 | 1 | 1.0 | 1.0 |
| Citation/evidence | 0 | 0 | 3 | 1 | Undefined | 0.0 |
| Permission/actual-state | 1 | 0 | 2 | 1 | 1.0 | 0.333 |

The citation precision denominator is undefined because no positive citation prediction was made.

## Prompt optimisation

The optimizer method now proposes a candidate from base instructions and feedback, tests retained and degraded candidates, and invokes the existing regression rollback decision. The degraded source-change-ignoring candidate is rejected. Two frozen stress traces are excluded from optimizer feedback.

## Remaining limitations

- Live prompt optimization was not expanded into a broad model evaluation.
- The 48-run matrix remains offline preserved evidence.
- Full live four-strategy investigation is not completed.
