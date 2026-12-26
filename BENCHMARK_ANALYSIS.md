# Benchmark Analysis

## Overall comparison

- Baseline: 11/12 passed.
- Proposed: 12/12 passed.
- Improvement: the proposed system fixes C12 while retaining all baseline-passing cases.
- C10 repeatability: baseline 3/3, proposed 3/3.
- C12 repeatability: baseline 0/3, proposed 3/3.

## Per-case result

The proposed system passed C01-C12. The baseline passed C01-C11 and failed C12.

## Prompt-condition result

No additional prompt-condition benchmark was executed. The 36-run required protocol has no static/manual/automatic split. The previously preserved 48-run offline matrix remains separate.

## Reliability

- Proposed C10/C12 all-three success: yes.
- Baseline C10 all-three success: yes.
- Baseline C12 all-three success: no.
- Proposed repeat count: 6/6 passed.
- Baseline repeat count: 3/6 passed.

## Permission and citation correctness

The common benchmark adapters returned `policy_violations: 0` for the measured runs. The live research acceptance evidence separately confirms permitted actors and exact citation/source validation.

## Operational measurements

- Total common benchmark model tokens: unavailable; adapters report null token values.
- Estimated common benchmark model cost: unavailable; adapters report null cost.
- Live research cost: separately measured in live acceptance evidence.
- Latencies: raw wall and elapsed values are preserved in the benchmark JSON and manifest.
- Execution type: deterministic/offline adapters.

## Limitations

- These 36 common runs do not establish legal-answer correctness or live model behavior.
- The proposed and baseline adapters are deterministic benchmark adapters, not live LLM executions.
- Prompt optimization and live prompt matrix work remain outside this 36-run protocol.
