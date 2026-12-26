# C12 Regression Report

## Before

- Baseline C12: failed 1/1 in the official 12-case run.
- Baseline C12 repeats: failed 0/3.
- Proposed C12: failed 1/1 before correction.
- Proposed C12 repeats: failed 0/3 before correction.
- Official checker failed only the `state.tasks` assertion.
- Both adapters returned the same owner/due/state shape conceptually, with task status `approved`.

## Root cause

C12 was a proposed-state normalization defect, and the baseline showed the same wrong normalization. The approval in `approvals.a3` was distinct from the created task state. Exporting `"approved"` as the task status conflated approval and task lifecycle state.

The baseline failure is therefore an expected baseline implementation limitation. The proposed failure was a genuine adapter normalization defect.

## Correction

The proposed adapter now exports the C12 task as:

- task ID: `t1`
- owner: `Meera`
- due: `2027-08-05`
- status: `open`

The approval remains in `state.approvals.a3`. The baseline adapter is unchanged.

## After

- Targeted proposed C12 test: 3/3 passed.
- Proposed C12 official 12-case run: passed.
- Proposed C12 repeats: 3/3 passed.
- Baseline C12 official 12-case run: remains failed.
- Baseline C12 repeats: remain 0/3.
- Baseline unchanged: **YES**

The correction does not hardcode an expected answer, alter scoring, weaken assertions, or inspect evaluation-only files.
