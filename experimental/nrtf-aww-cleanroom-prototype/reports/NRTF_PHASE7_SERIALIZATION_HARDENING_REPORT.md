# NRTF Phase 7 - Serialization Hardening Report

**Date:** 2026-12-02T22:44:37.866178+00:00
**Result:** PASS

## Hardening tests
- Valid snapshot load.
- Missing fields, bad format/version, invalid config values.
- Invalid special-token mappings, duplicate/non-contiguous/invalid-type IDs.
- Integrity hash mismatch detection.
- Unexpected extra fields: tolerated when integrity recomputed correctly (safe behavior documented).
- Truncated/invalid JSON and invalid top-level types rejected.
- Deterministic repeated save (byte-identical).
- Fresh-process load.
- Large malformed structures rejected.

## Contract note
No integrity checks weakened. Loader remains fail-safe on invalid/mismatched payloads.

## Evidence
`tests/test_phase7_serialization_hardening.py` (16 tests), `evidence/phase7/logs/pytest_all.log`.
