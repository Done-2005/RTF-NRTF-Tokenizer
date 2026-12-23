# `relational-token-framework-v4` (`rtf_v4` v0.4.1 Patch Release)

> [!NOTE]
> **Engineering / Non-Canonical Line:** Not formally promoted. The sole canonical approved release remains **`RTF 0.2.1`** ([`rtf_published/relational-token-framework/`](../../rtf_published/relational-token-framework/)).

**Status:** Bounded Defect-Remediation Engineering Patch *(Preserves Canonical `RTF 0.2.1` and Phase 8 `RTF 0.4.0` Untouched)*  
**Package / Import:** `relational-token-framework-v4` (`0.4.1`) / `import rtf_v4`  
**Dependencies:** Python `>= 3.10`, zero external runtime dependencies.

## Remediated Defects (Over `v0.4.0`)
- **`DEF-NEW-RTF-01`:** `decode_bytes(ids, strict=True)` no longer raises `ValueError` on self-encoded OOV streams emitting `UNK_ID` when `byte_fallback=False`, while still rejecting injected `UNK_ID` when `byte_fallback=True`.
- **`DEF-NEW-RTF-02`:** `decode()` and `decode_bytes()` now reject raw `str`/`bytes`/`bytearray` containers uniformly via `TypeError`.
- **`DEF-NEW-RTF-03`:** `kind="char"` with `strict=True` now enforces `UNK_ID` and unexpected-`EOS_ID` rejection rather than bypassing strict validation.
- **`DEF-NEW-RTF-04`:** `fit_texts()` respects restricted `domains` lists (`T:<DOMAIN>` tagging), `encode_bytes()` falls back to configured domain tags, and `kind="char"` enforces `max_vocab >= 3` at `__init__`.

Preserves full `format_version=4` snapshot compatibility with `RTF v0.4.0`.

```powershell
pip install --no-deps .
pytest tests -q   # 6 passed
```
