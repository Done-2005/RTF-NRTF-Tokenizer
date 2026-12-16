# NRTF Phase 6 - Serialization Test Report

**Date:** 2026-12-02T22:29:06.184214+00:00
**Result:** PASS (executed)

## Covered
- Save/load round-trip preserves vocab and encode behavior.
- Deterministic serialized output (byte-identical repeated save).
- Fresh-process load via subprocess.
- Corrupted payload rejected (integrity hash mismatch).
- Missing fields rejected.
- Invalid vocab mappings rejected.

## Snapshot format
- `format=nrtf-aww-cleanroom-snapshot`, `version=1`
- SHA-256 integrity over canonical JSON payload of format/version/config/vocab.
