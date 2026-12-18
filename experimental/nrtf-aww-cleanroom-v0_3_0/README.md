# `nrtf-aww-cleanroom-v3` (`nrtf_v3` v0.3.0 — Non-Canonical Prototype)

> [!WARNING]
> **Classification:** `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0`  
> This package is an experimental research prototype kept strictly separate from `RTF`. External identity, ownership, rights, and canonical NRTF/AWW acceptance gates remain **UNRESOLVED**.

**Package / Import:** `nrtf-aww-cleanroom-v3` / `import nrtf_v3` (`AwwCleanroomTokenizerV3`)  
**Dependencies:** Python `>= 3.10`, zero external runtime dependencies.

## Key Characteristics
- Preserves exact raw bytes (`original_bytes == reconstructed_bytes` SHA-256 `100.0%` across `1,755/1,755` docs) and `0.00%` corpus OOV (`max_vocab_size >= 259`).
- Adds `encode_bytes()`, `decode_bytes()`, NUL (`\x00`) preservation, and localized `\ufffd` UNK isolation.
- Precomputed `_id_to_bytes` lookup and span refinements deliver `22.28 MB/s` CPython Stdlib raw-byte decode (`3.97x` vs `0.2.0*`), `12.28 MB/s` encode, `0.4047 tok/B`, `86,314 B` snapshot JSON.

```powershell
pip install --no-deps .
pytest tests -q   # 4 passed
```
