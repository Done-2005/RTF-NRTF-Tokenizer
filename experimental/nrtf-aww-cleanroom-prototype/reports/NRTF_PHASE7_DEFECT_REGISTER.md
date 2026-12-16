# NRTF Phase 7 - Defect Register

**Date:** 2026-12-02T22:44:37.866178+00:00

| ID | Severity | Component | Description | Repro | Root cause | Fix | Proof | Contract change |
|---|---|---|---|---|---|---|---|---|
| D7-001 | Low/Test hygiene | `tests/test_tokenizer.py` | Non-Latin test strings were mojibake/corrupted in source, reducing clarity | Inspect test source; strings contained replacement/corrupt chars | Prior write/encoding artifact | Replaced with explicit Unicode Cyrillic/Japanese literals; UTF-8 no-BOM write | All 15 original tests still pass; full suite 60 pass | No |
| D7-002 | Observation | packaging/build | Independent builds not byte-reproducible | Two temp-copy builds compared | Wheel/sdist timestamp metadata | Not "fixed" (would change build policy); accurately reported | `build_repro.json`, `build_repro_inspect.json` | No |

## Open/non-defect observations
- Extra snapshot fields are tolerated when integrity is valid (safe); documented.
- No tokenizer implementation defect found by Phase 7 tests.
