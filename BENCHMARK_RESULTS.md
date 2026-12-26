# Benchmark Results

## Required count reconciliation

The official assignment protocol requires:

- 12 baseline common-case runs
- 12 proposed-system common-case runs
- C10/C12 repeated runs: 3 trials each for baseline and proposed
- Total: `36` runs

The existing 48-run matrix is a separate prior deterministic/static-manual-automatic matrix. It is preserved as prior evidence and is not relabeled or counted as the required 36-run common benchmark.

No live API was used for the adapters: these 36 common benchmark runs are deterministic/offline. Live VAIDH research acceptance remains recorded separately.

## Main benchmark

| System | Runs | Passed | Failed |
|---|---:|---:|---:|
| Baseline | 12 | 11 | 1 |
| Proposed | 12 | 12 | 0 |

The baseline failure is C12.

## C10/C12 repeats

| System | C10 3/3 | C12 3/3 | All-three C10/C12 success |
|---|---:|---:|---|
| Baseline | 3/3 | 0/3 | No |
| Proposed | 3/3 | 3/3 | Yes |

## Prompt conditions

The official starter 36-run protocol uses the static adapter interface only. The 48-run matrix records static, manual and automatic prompt conditions as separate prior offline evidence. No prompt-matrix rerun was started here.

## Execution evidence

Machine-readable manifest:

- `validation_evidence/benchmark_run_manifest.json`

Raw outputs:

- `runtime/benchmark_baseline_final.json`
- `runtime/benchmark_proposed_final.json`
- `runtime/benchmark_baseline_repeats.json`
- `runtime/benchmark_proposed_repeats.json`
