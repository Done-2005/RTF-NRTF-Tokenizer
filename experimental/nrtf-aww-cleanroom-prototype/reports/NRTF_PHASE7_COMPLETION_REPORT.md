# NRTF Phase 7 - Completion Report

**Date:** 2026-12-02T22:44:37.866178+00:00
**Final status:** `NRTF_PHASE7_INDEPENDENT_VALIDATION_COMPLETE_INTERNAL_ONLY`

## 1. Tests executed and passed
- Total collected: 60 tests.
- Result: **60 passed, 0 failed**. Log: `evidence/phase7/logs/pytest_all.log`.
- Includes all 15 Phase 6 tests plus 45 Phase 7 tests (decode matrix, property/fuzz, serialization hardening, OOV synthetic).

## 2. Tests failed / not executed
- Failed: none.
- Not executed: no external-corpus OOV validation (no approved corpus; by design).

## 3. Defects discovered and corrections
- D7-001 (low): mojibake in Phase 6 non-Latin test strings; corrected test clarity, no contract/behavior change; all tests pass.
- D7-002 (observation): build artifacts not byte-reproducible due to timestamps; accurately reported, not claimed reproducible.

## 4. Decode behavior / ambiguities
- `stop_at_eos`/`skip_special` matrix validated across 10 scenarios x 4 combinations. Default behavior unchanged. No contract ambiguity requiring behavior change.

## 5. Serialization validation
- Malformed/corrupted/invalid snapshots rejected safely; deterministic byte-identical save; fresh-process load OK. No integrity weakening.

## 6. Packaging and reproducibility
- Wheel+sdist build OK; clean offline install/import outside source OK; RECORD/metadata present.
- Two independent builds: not byte-identical due to timestamps/metadata. **Reproducible builds not claimed.**

## 7. OOV synthetic validation
- Synthetic known-answer tests pass for counts/rates/split/JSON/CSV/empty-eval. Historical 25.12% remains `HISTORICAL_UNVALIDATED`.

## 8. Manifest verification
- Phase 6 manifest preserved. Phase 7 source manifest (33) and evidence manifest (48) verified: bad entries [] / [].

## 9. Protected hashes (final)
- Original AWW 0.1.0: `4195c8685e1e59fb70d21671db5a2b96fd80c7ed1a8bea417df257acea501e84` (unchanged).
- Frozen RTF 0.2.2-rc1: `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64` (unchanged).

## 10. Remaining limitations
- Technical: build reproducibility not established; OOV not validated on approved corpus; broader fuzz/property depth can be expanded.
- Legal/distribution: AWW remains NOT_CANONICAL; original AWW rights unresolved (Phase 5); prototype rights/distribution review pending; no public distribution/release authorization.
- Isolation: no original AWW/RTF artifacts modified; no RTF merge.
