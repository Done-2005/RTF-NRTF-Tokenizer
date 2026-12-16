# NRTF Phase 6 - Remaining Blockers

**Date:** 2026-12-02T22:29:28.173967+00:00

| ID | Blocker | Impact | Status |
|---|---|---|---|
| RB-LEGAL-01 | Original AWW 0.1.0 rights/provenance unresolved (R-01..R-05,R-07,R-08 missing; R-06,R-09 partial) | Cannot repair/redistribute original-derived artifact; clean-room prototype still needs rights/distribution review before release | BLOCKED |
| RB-DIST-01 | No approved license/distribution decision for prototype | Cannot publish/canonicalize/distribute | BLOCKED |
| RB-OOV-01 | Approved OOV corpus/rights/manifest unavailable in this phase | Cannot validate historical 25.12% or claim validated OOV | BLOCKED |
| RB-CANON-01 | C1-C11 not satisfied | AWW remains NOT_CANONICAL | BLOCKED |
| RB-VAL-01 | Broader corpus/compatibility/fuzz/property testing not run | Residual behavior risk | OPEN |

## Preserved invariants
- Original AWW 0.1.0 wheel unchanged: `4195c8685e1e59fb70d21671db5a2b96fd80c7ed1a8bea417df257acea501e84`.
- Frozen RTF 0.2.2-rc1 wheel unchanged: `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64`.
- RTF untouched.
