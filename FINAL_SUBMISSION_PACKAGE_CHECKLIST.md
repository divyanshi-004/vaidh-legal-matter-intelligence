# Final Submission Package Checklist

## Package integrity

- [x] Archive regenerated after all necessary corrections
- [x] SHA-256 manifest generated for the archive and included files
- [x] Archive re-extracted and tested in an isolated directory
- [x] No `.env`, API keys, virtual environments, caches, bytecode or runtime SQLite files
- [x] No hardcoded absolute local paths
- [x] Supplied dataset kept separately from the archive

## Reproduction

- [x] Fresh environment dependency installation
- [x] 66 pytest tests passed
- [x] Official dataset validator passed
- [x] CLI benchmark compatibility passed
- [x] Offline Task 1-5 experiment CLI passed
- [x] Streamlit startup and `/_stcore/health` passed
- [x] Permission, approval, memory and recovery tests passed

## Evidence

- [x] 36-run benchmark evidence
- [x] 48-run prompt matrix evidence
- [x] Task 1-5 raw experiment traces
- [x] Live API and research acceptance evidence
- [x] Regression and final validation evidence
- [x] Machine-readable run manifests

## Assignment limitation

- [x] Task 2 prompt-input comparison documented as not a genuine separate model-configuration comparison
