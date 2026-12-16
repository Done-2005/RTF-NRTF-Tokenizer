# NRTF Phase 7 - Baseline Report

**Date:** 2026-12-02T22:44:37.866178+00:00
**Workspace:** `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001`
**Phase 6 status:** `NRTF_PHASE6_CLEANROOM_IMPLEMENTATION_COMPLETE`

## Protected hashes (pre-test verified)
- Original AWW 0.1.0: `4195c8685e1e59fb70d21671db5a2b96fd80c7ed1a8bea417df257acea501e84` (expected match: True)
- Frozen RTF 0.2.2-rc1: `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64` (expected match: True)

## Baseline state
- Package: `nrtf-aww-cleanroom-prototype` / `nrtf_aww_cleanroom` / `0.1.0`
- Existing Phase 6 tests: 15, passing baseline.
- Phase 6 manifest preserved: `NRTF_PHASE6_EVIDENCE_MANIFEST.sha256` (41 entries).
- Existing dist artifacts: {'nrtf_aww_cleanroom_prototype-0.1.0-py3-none-any.whl': 'ce475cd380e04beaf452455b0790f353ae75675678816135b0bdfc6232f98c17', 'nrtf_aww_cleanroom_prototype-0.1.0.tar.gz': '6b9b1de5549ee803deedbe2220fbd99413cce6cd08aebb5fea7a9b31c8eb83af'}
- Python: 3.12.10 (tags/v3.12.10:0cc8128, Apr  8 2025, 12:21:36) [MSC v.1943 64 bit (AMD64)]
- Platform: Windows-11-10.0.26300-SP0

## Baseline observations
- Phase 6 manifest includes generated volatile artifacts (`.pytest_cache`, `__pycache__`, `.pyc`, `.egg-info`) ? classified in Phase 7; not silently deleted.
- Decode API exposes `stop_at_eos` and `skip_special` (defaults True/True).
- Serialization uses deterministic JSON + SHA-256 integrity; loader rejects missing fields/format/version/integrity mismatch/invalid vocab.
- OOV script exists; historical 25.12% remains `HISTORICAL_UNVALIDATED`.

## Phase 7 scope
Add decode matrix, property/fuzz, serialization hardening, packaging/reproducibility, OOV synthetic validation, defect register, source/evidence manifests, and final verification.
