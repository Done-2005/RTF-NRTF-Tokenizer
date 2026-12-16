# NRTF Phase 7 - OOV Tool Validation Report

**Date:** 2026-12-02T22:44:37.866178+00:00
**Result:** PASS (synthetic known-answer validation)

## Validated
- Known-answer synthetic corpus: total/unknown occurrences, unique types/unknown types, occurrence-weighted and unique-type OOV rates, split handling, JSON/CSV consistency, SHA-256/corpus metadata fields.
- Empty-eval handling returns null rates.

## Guardrails
- No unapproved external corpus used.
- Historical `25.12%` remains `HISTORICAL_UNVALIDATED`.
- No OOV validation claim beyond synthetic tooling correctness.

## Evidence
`tests/test_phase7_oov_tool.py` (2 tests), `scripts/measure_oov.py`.
