# NRTF Phase 6 - Original AWW Comparison (Behavior-Level)

**Date:** 2026-12-02T22:29:28.173967+00:00
**Scope:** Behavior-level comparison against Phase 4 contract. No original source code copied. No equivalence claim.

| Area | Phase 4/contract expectation | Clean-room prototype behavior | Evidence | Difference / unresolved |
|---|---|---|---|---|
| Identity | Original 0.1.0 immutable; repaired candidate future proposal | New prototype `nrtf-aww-cleanroom-prototype`/`nrtf_aww_cleanroom`/0.1.0 | pyproject, packaging report | Intentionally different identity; not repair of original |
| Tokenization | Atomic whole-word, whitespace-delimited | NFC normalize + `split()` | tokenizer tests | Matches contract intent |
| NFC | Explicit NFC, composed/decomposed collapse | Implemented NFC; composed/decomposed same IDs | unicode tests | Matches DEC-03 A |
| Specials | `<pad>=0,<unk>=1,<eos>=2` | Same fixed mapping | tests | Match |
| Unknown policy | `unk` and `error` | Implemented both | tests | Match |
| Decode | Strict invalid-ID handling | Reject bool/non-int/negative/OOB | tests | Match |
| Serialization | Deterministic save/load, integrity validation, fresh-process | JSON v1 + SHA-256 integrity, fresh-process subprocess | serialization tests | Implementation detail (hash) justified by integrity requirement |
| Packaging | Installable, RECORD, sdist/wheel | Wheel+sdist built; RECORD present; clean offline install/import pass | packaging report | Prototype packaging passes; rights/distribution still pending |
| OOV 25.12% | HISTORICAL_UNVALIDATED | Tool implemented, no claim | OOV report | Unresolved until corpus/rights/repro available |

## Conclusion
Behavior-level contract implemented for tested scope. **No claim of exact equivalence** to original AWW 0.1.0; original rights/provenance unresolved and original package remains isolated.
