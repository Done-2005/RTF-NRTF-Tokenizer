# nrtf-aww-cleanroom-prototype

Independent clean-room Atomic Whole-Word (AWW) tokenizer prototype for the NRTF workstream.

## Status
- Internal research/evaluation prototype.
- Rights and distribution review pending.
- **Not** a repaired build of original `nrtf-aww-experiment` 0.1.0.
- **Not** canonical NRTF/AWW.
- **Not** authorized for public distribution.

## Identity
- Distribution: `nrtf-aww-cleanroom-prototype`
- Import package: `nrtf_aww_cleanroom`
- Version: `0.1.0`

## Contract (implemented)
- Atomic whole-word tokenization, whitespace-delimited boundaries (`str.split()` over NFC-normalized text).
- Explicit NFC Unicode normalization before tokenization.
- Special tokens: `<pad>=0`, `<unk>=1`, `<eos>=2`.
- Deterministic vocabulary construction and token IDs.
- Unknown policies: `unk` (map to `<unk>`) or `error` (raise).
- Strict decode: rejects invalid IDs/types/out-of-range/bool.
- Deterministic JSON serialization/deserialization with integrity validation.
- Fresh-process save/load verification supported by tests.

## Non-goals / exclusions
- No casing/punctuation/stemming/subword/byte fallback/BPE behavior.
- No claim of equivalence to original AWW 0.1.0.
- No RTF dependency or RTF artifact reuse.

## Build
```bash
python -m build
```

## Test
```bash
python -m pytest -q
```

## OOV tool
See `scripts/measure_oov.py`. Historical 25.12% remains `HISTORICAL_UNVALIDATED`.
