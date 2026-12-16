# NRTF Phase 6 - OOV Methodology Implementation

**Date:** 2026-12-02T22:29:28.173967+00:00
**Status:** Tooling implemented; no corpus OOV result claimed.

## Implemented tool
- `scripts/measure_oov.py` (CLI) computes OOV from a supplied corpus file.
- Output: machine-readable JSON and CSV.

## Protocol fields recorded
- corpus path, SHA-256, rights status (`UNKNOWN_UNVERIFIED` unless externally supplied), normalization NFC, whitespace tokenization unit.
- train/eval split ratio, line counts.
- total token occurrences, unknown token occurrences.
- unique token types, unique unknown token types.
- occurrence-weighted OOV rate, unique-type OOV rate.
- `historical_25_12_percent = HISTORICAL_UNVALIDATED`.

## Guardrails
- No 25.12% validation claim.
- No corpus rights assumed.
- No RTF data/artifacts used.

## Blocked for validated OOV claim
Approved corpus identity/version/rights, manifest, reproducible command log, and independent reproduction evidence required (DEC-05).
