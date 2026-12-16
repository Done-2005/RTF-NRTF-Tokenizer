# NRTF Phase 6 - Tokenizer Test Report

**Date:** 2026-12-02T22:29:06.184214+00:00
**Result:** PASS (executed)

## Execution
- Command: `python -m pytest -q tests/test_tokenizer.py` with `PYTHONPATH=src`
- Log: `evidence/test_logs/pytest.stdout.txt`, `pytest.stderr.txt`, `pytest.manual.log`
- Pytest summary: `...............                                                          [100%]`

## Covered behavior
- Single-word, multi-whitespace, repeated words, empty/whitespace-only, leading/trailing whitespace.
- Unknown policies `unk` and `error`.
- Deterministic vocabulary construction.
- Valid special IDs/EOS handling.
- Invalid ID rejection: negative, OOB, bool, non-int.
- Save/load round-trip and deterministic serialized output.
- Fresh-process load/encode.
- Corrupted payload/integrity mismatch rejection.
- Missing fields/invalid vocab rejection.

## Limitations
- Suite is behavior-level and not exhaustive; no claim of equivalence to original AWW 0.1.0.
