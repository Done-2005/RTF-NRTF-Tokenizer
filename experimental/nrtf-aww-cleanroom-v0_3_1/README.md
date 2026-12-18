# `nrtf-aww-cleanroom-v3` (`nrtf_v3` v0.3.1 Patch — Non-Canonical Prototype)

> [!WARNING]
> **Classification:** `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1`  
> Experimental patch over `v0.3.0` (preserved untouched). Strictly separated from `RTF`. External identity, ownership, rights, and canonical NRTF/AWW acceptance gates remain **UNRESOLVED**.

## Remediated Defects (Over `v0.3.0*`)
- **`DEF-NEW-NRTF-01`:** `fit()` in `exact_byte_fallback` mode now bounds `_CORE_WS_SEED` insertion by `max_vocab_size`, fixing `fit()` crashes across `259 <= max_vocab_size <= 279` while preserving exact byte round-trip.
- **`DEF-NEW-NRTF-02`:** `_set_vocab()` raises `TokenizerError` on corrupted non-hex `<0x..>` tokens, `load()` runs `validate()` invariants and accepts compatible non-canonical `v0.3.0`/`v0.3.1` snapshots, and `bytearray` ID containers are rejected uniformly.
- **`DEF-NEW-NRTF-03`:** `legacy_ws_nfc` `decode()` honors `on_unk="strict"` when `skip_special=False`.

```powershell
pip install --no-deps .
pytest tests -q   # 7 passed
```
