# NRTF Phase 7 - Decode Contract Test Report

**Date:** 2026-12-02T22:44:37.866178+00:00
**Result:** PASS

## Matrix coverage
- Combinations: `stop_at_eos` x `skip_special` = 4.
- Scenarios: EOS begin/middle/end, tokens after EOS, multiple EOS, PAD before/after EOS, UNK before/after EOS, empty, only specials, only EOS = 10.
- Total matrix assertions: 40.

## Observed behavior (documented)
- `stop_at_eos=True`: decoding stops before emitting EOS; tokens after EOS ignored.
- `stop_at_eos=False`: EOS token is processed; if `skip_special=True` it is skipped, if `False` `<eos>` emitted.
- `skip_special=True`: `<pad>,<unk>,<eos>` omitted from output (subject to stop_at_eos).
- `skip_special=False`: special token strings emitted unless stopped by EOS rule.
- Default behavior unchanged: `decode(..., skip_special=True, stop_at_eos=True)`.

## Determinism
Each scenario asserted deterministic across repeated calls.

## Evidence
- Test: `tests/test_phase7_decode_matrix.py` (5 tests).
- Machine matrix: `evidence/phase7/machine/decode_matrix.json`.
- Pytest log: `evidence/phase7/logs/pytest_all.log`.
