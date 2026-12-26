# Task 4 Full Event Replay Report

## Replay status

PASS: all 16 events in `story/events.jsonl` were replayed for reactive, proactive and adaptive strategies.

The replay uses the supplied timestamps and event types, applies the trusted active actors, creates exact Matter A approvals, arms and applies the commit-before-timeout fault, restarts the workflow store, redelivers S08, and preserves sandbox idempotency.

## Strategy results

| Strategy | Events | Proposals | Duplicate effects | Recovery | Latency |
|---|---:|---:|---:|---|---:|
| Reactive | 16 | 0; window changes deferred | 1 redelivered effect detected | PASS | 49.40 ms |
| Proactive | 16 | 3 | 1 redelivered effect detected | PASS | 29.72 ms |
| Adaptive | 16 | 3 | 1 redelivered effect detected | PASS | 30.61 ms |

Proactive and adaptive proposals were created or modified at E02, E05 and E08. Reactive replay deferred observation-window changes.

## Permission and approval results

- Nisha created AP-A-01 and AP-A-02 exact approvals.
- Dev executed the sandbox reminder only after approval and matter/actor checks.
- E08 notice v2 was observed before the v2 approval write path.
- The S08 redelivery was detected by the workflow store and did not create a second committed effect.
- Worker restart retained the existing workflow store and mock-tool ledger.

## Duplicate verification

For each strategy, the actual workflow ledger contains:

- One action execution row
- Stable idempotency key `story-hearing-reminder-v2`
- One approved action ID and approval ID
- Duplicate detection before re-execution
- No duplicate sandbox effect
- Unrelated state preserved

The result therefore proves both detection and effect prevention, not merely duplicate-event logging.

## Raw evidence

- `validation_evidence/experiments/task4_full_replay_summary.json`
- `validation_evidence/experiments/task4_full_replay_reactive.json`
- `validation_evidence/experiments/task4_full_replay_proactive.json`
- `validation_evidence/experiments/task4_full_replay_adaptive.json`
