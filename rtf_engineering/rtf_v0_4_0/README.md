# `relational-token-framework-v4` (`rtf_v4` v0.4.0)

> [!NOTE]
> **Engineering / Non-Canonical Line:** Not formally promoted. The sole canonical approved release remains **`RTF 0.2.1`** ([`rtf_published/relational-token-framework/`](../../rtf_published/relational-token-framework/)).

**Status:** Phase 8 Validated Engineering Release Candidate *(Preserves Canonical `RTF 0.2.1` Untouched)*  
**Package / Import:** `relational-token-framework-v4` / `import rtf_v4`  
**Dependencies:** Python `>= 3.10`, zero external runtime dependencies.

## Key Engineering Changes (vs `RTF 0.3.0`)
- Added raw binary APIs `encode_bytes()` and `decode_bytes(strict=...)` handling NUL (`\x00`), arbitrary raw non-UTF-8 bytes, and lone-surrogate rejection.
- Reduced CPython Stdlib tokens/byte `-38.1%` (`1.1268 -> 0.6975`) and byte fallback `-85.0%` (`31.54% -> 4.73%`), improving raw-byte decode throughput `3.05x` (`4.18 -> 12.73 MB/s`) and encode `+96.6%` (`2.66 -> 5.23 MB/s`).
- Removed duplicate `stoi` snapshot mapping (`save()` / `load()` SHA-256 verified), cutting snapshot disk size `-22.3%` to `-59.9%`.
- Trade-off: Precomputed lookup tables increased `fit_peak_mb` (`9.60 -> 20.19 MiB` on Stdlib), and `[T, R, V]` typed triples remain longer (`0.698 tok/B`) than untyped BPE.

## Install & Test

```powershell
pip install --no-deps .
pytest tests -q   # 5 passed
```

See the root [`INSTALL_AND_QUICKSTART.md`](../../INSTALL_AND_QUICKSTART.md) for verified API examples.
