# `relational-token-framework-v3` (`rtf_v3` v0.3.0)

> [!NOTE]
> **Engineering / Non-Canonical Line:** Not formally promoted. The sole canonical approved release remains **`RTF 0.2.1`** ([`rtf_published/relational-token-framework/`](../../rtf_published/relational-token-framework/)).

**Status:** Phase 7 Engineering Version *(Superseded by `rtf_v4` v0.4.0; Historical Phase 7 Baseline Preserved)*  
**Package / Import:** `relational-token-framework-v3` / `import rtf_v3`  
**Dependencies:** Python `>= 3.10`, zero external runtime dependencies.

## Role
Fixed `RTF-SER-01` (`char` mode serialization bug from `0.2.1`), introduced `byte_fallback=True`, `preserve_whitespace=True` (`WS_<hex>`), `split_subwords`, and SHA-256 verified snapshots achieving `0.00%` corpus OOV and `100.0%` raw-text round-trip across GSM8K, CPython Stdlib, and MBPP. Superseded for performance/fallback efficiency by `rtf_v4` (`0.4.0`).

```powershell
pip install --no-deps .
pytest tests -q   # 5 passed
```
