# NRTF Phase 6 - Source Isolation Report

**Date:** 2026-12-02T22:28:47.100813+00:00
**Workspace:** `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001`
**Status:** Clean-room prototype implemented in isolated workspace.

## Isolation controls
- New workspace created: `NRTF_AWW_CLEANROOM_IMPLEMENTATION_001`; no implementation in `RTF_NRTF_OPTIMIZER_POC`.
- No original AWW source copied/adapted/refactored. Implementation authored from behavior-level Phase 1-5 requirements.
- Original AWW wheel/source used only as historical/verification reference; no code extraction.
- Original wheel untouched: `<workspace>/RTF_NRTF_OPTIMIZER_POC\artifacts\nrtf_aww_experiment-0.1.0-py3-none-any.whl` SHA-256 `4195c8685e1e59fb70d21671db5a2b96fd80c7ed1a8bea417df257acea501e84`.
- Frozen RTF untouched: `<workspace>/RTF_NRTF_PHASE7_RTF_IMPLEMENTATION_001\dist_phase8\relational_token_framework-0.2.2rc1-py3-none-any.whl` SHA-256 `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64`.

## Requirements sources (behavior-level)
- `NRTF_PHASE4_FINAL_TECHNICAL_DECISION_REGISTER.md` (DEC-03 NFC Option A, DEC-04 identity, DEC-05 OOV, DEC-06 C1-C11, DEC-07 phasing).
- `NRTF_PHASE4_VALIDATION_SPECIFICATION.md`, Phase 3/4 contract/OOV/packaging reports.
- Phase 5 rights gate: original 0.1.0 rights unresolved; this phase creates independent prototype with distinct identity.

## Ambiguities recorded
- Decode behavior when `skip_special=False` and EOS present: implemented deterministic options (`stop_at_eos`, `skip_special`); default decode returns user tokens joined by space and stops at EOS.
- Save/load integrity: implemented SHA-256 canonical payload integrity (not present in original contract docs beyond determinism/integrity validation requirement).
- OOV measurement corpus: no approved corpus bundled; tool implemented, no 25.12% validation claim.

## No-modification verification
Original AWW package files and frozen RTF wheel hashes verified unchanged at end of phase.
