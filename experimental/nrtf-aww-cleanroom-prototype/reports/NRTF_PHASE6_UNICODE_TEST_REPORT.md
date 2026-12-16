# NRTF Phase 6 - Unicode Test Report

**Date:** 2026-12-02T22:29:06.184214+00:00
**Result:** PASS (executed within pytest suite)

## Covered cases
- NFC normalization: composed `caf?` and decomposed `cafe\u0301` encode to identical IDs; decode returns NFC composed form.
- Non-Latin text: Cyrillic and Japanese tokens tokenized/decoded deterministically.

## Contract note (DEC-03 Option A)
Form-collapse is explicit: canonically equivalent NFC/NFD forms map to same token IDs after NFC normalization. Not form-lossless. No silent behavior change.
