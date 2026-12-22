# RTF & NRTF Tokenizers

**Repository role:** Source packages, package tests, and version governance for two strictly separated tokenizer architectures maintained by `Done-2005`:
1. **Track A — Relational Token Framework (`RTF`)**: Explicit typed `[T, R, V]` (`Tag`, `Role`, `Value`) structural representation and byte-exact engineering extensions.
2. **Track B — `NRTF` Clean-Room Prototypes (`NON_CANONICAL_INTERNAL_PROTOTYPE_*`)**: Compact atomic whole-word + byte-fallback prototypes kept strictly separate and **non-canonical**.

> [!IMPORTANT]
> **Architectural & Governance Boundaries**
> - **RTF and NRTF remain completely separate.** There are zero shared runtime imports or merged implementations between Track A and Track B.
> - **`RTF 0.2.1`** (`rtf_published/relational-token-framework/`) is the **canonical published baseline** and is preserved unmodified.
> - **`RTF 0.3.0`** (Phase 7) and **`RTF 0.4.0`** (Phase 8 validated engineering candidate) are engineering versions preserving `[T, R, V]` structure while adding lossless byte-exact reconstruction and 0% corpus OOV via deterministic `R:UTF8_BYTE` fallback. Neither is automatically promoted to canonical release status without explicit release ratification.
> - **`NRTF 0.1.0` / `0.2.0` / `0.3.0`** (`experimental/`) are **strictly non-canonical internal prototypes** (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0`). Identity, ownership, rights, and canonical AWW/NRTF acceptance gates remain unresolved; technical benchmark improvements do not grant canonical status.

---

## Available Versions & Architecture Summary

| Architecture | Version | Path | Status | Reconstruction & OOV | CPython Stdlib (`1,301,038 B`, `repeat=5`) |
|---|---|---|---|---|---|
| **RTF** | `0.2.1` | [`rtf_published/relational-token-framework/`](rtf_published/relational-token-framework/) | **Canonical Published Baseline** *(Preserved)* | Lossy (`0%` raw-byte round-trip); `3.69%` Stdlib `<unk>`; `RTF-SER-01` (`char` bug) | `0.2598 tok/B`, `5.94 MB/s` enc, `54.71 MB/s` *lossy symbol decode*, `6.77 MB` snapshot |
| **RTF** | `0.3.0` | [`rtf_engineering/rtf_v0_3_0/`](rtf_engineering/rtf_v0_3_0/) | Phase 7 Engineering Version | `100.0%` raw-text round-trip (`exact_ws`); `0.00%` OOV via `B_xx` fallback | `1.1268 tok/B`, `2.66 MB/s` enc, `4.18 MB/s` *raw-byte decode*, `796,785 B` snapshot |
| **RTF** | `0.4.0` | [`rtf_engineering/rtf_v0_4_0/`](rtf_engineering/rtf_v0_4_0/) | Phase 8 Engineering Candidate | `100.0%` raw-byte SHA-256 (`1,755/1,755` docs + `\x00` + binary bytes); `0.00%` OOV | `0.6975 tok/B`, `5.23 MB/s` enc, `12.73 MB/s` *raw-byte decode* (`3.05x`), `618,806 B` snapshot |
| **RTF** | **`0.4.1`** | [`rtf_engineering/rtf_v0_4_1/`](rtf_engineering/rtf_v0_4_1/) | **Bounded Defect-Remediation Patch** *(over `0.4.0`)* | Fixes `DEF-NEW-RTF-01..04` (`byte_fallback=False` strict UNK, `bytes` container guard, `char` strict, `domains` scoping) | Preserves `0.4.0` format (`format_version=4`); `6/6` `pytest` passing |
| **NRTF\*** | `0.1.0` | [`experimental/nrtf-aww-cleanroom-prototype/`](experimental/nrtf-aww-cleanroom-prototype/) | **Historical Non-Canonical Baseline** *(Preserved)* | Lossy (`0%` raw-byte round-trip); `16.64%` Stdlib `<unk>` | `0.1092 tok/B`, `41.48 MB/s` enc, `41.57 MB/s` *lossy decode*, `4.16 MB` snapshot |
| **NRTF\*** | `0.2.0` | [`experimental/nrtf-aww-cleanroom-v0_2_0/`](experimental/nrtf-aww-cleanroom-v0_2_0/) | Phase 7 Non-Canonical Prototype | `100.0%` raw-text round-trip (`_SPAN_RE` + `<0x..>`); `0.00%` OOV | `0.5108 tok/B`, `9.62 MB/s` enc, `5.61 MB/s` *raw-byte decode*, `137,748 B` snapshot |
| **NRTF\*** | `0.3.0` | [`experimental/nrtf-aww-cleanroom-v0_3_0/`](experimental/nrtf-aww-cleanroom-v0_3_0/) | Phase 8 Non-Canonical Prototype | `100.0%` raw-byte SHA-256 (`1,755/1,755` docs + `\x00`); `0.00%` OOV | `0.4047 tok/B`, `12.28 MB/s` enc, `22.28 MB/s` *raw-byte decode* (`3.97x`), `86,314 B` snapshot |
| **NRTF\*** | **`0.3.1`** | [`experimental/nrtf-aww-cleanroom-v0_3_1/`](experimental/nrtf-aww-cleanroom-v0_3_1/) | **Latest Non-Canonical Patch** (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1`) | Fixes `DEF-NEW-NRTF-01..03` (`max_vocab_size 259..279` crash, `<0xzz>` hex error, `load()` `validate()`, `legacy` UNK) | Preserves `0.3.0*` format (`SNAPSHOT_VERSION=3`); `7/7` `pytest` passing |

*\*Decode numbers from legacy `0.2.1` (`54.71 MB/s`) and `0.1.0` (`41.57 MB/s`) measure lossy string/symbol reconstruction and are not comparable to bit-exact SHA-256 byte reconstruction (`decode_bytes`).*

---

## How Each Architecture Works

### 1. Relational Token Framework (`RTF 0.4.0` — Track A)
- **Structured `[T, R, V]` stream:** Input text or bytes is segmented by `tokenize_atoms_v4()` into atomic spans paired with domain tag `T:<DOMAIN>`, structural role `R:<ROLE>` (identifiers, whitespace runs `R:WHITESPACE`, delimiters `R:DELIMITER`, literals, operators, comments), and value `V:<VALUE>`.
- **Zero-OOV Byte Fallback & Exact Whitespace:** When `byte_fallback=True` and `preserve_whitespace=True`, any out-of-vocabulary byte sequence or unseen multi-char token falls back deterministically to `R:UTF8_BYTE` + `V:B_00..V:B_ff`, while whitespace spans serialize reversibly via hex (`WS_<hex>`), guaranteeing `original_bytes == reconstructed_bytes` (`strict=True` pair validation optional in `decode_bytes()`).
- **Serialization & Integrity:** Snapshots persist canonical `itos` plus config and a SHA-256 digest checked on `load()`, deriving `stoi` in memory (`-22.3%` to `-59.9%` disk size vs `0.3.0`).

### 2. NRTF Clean-Room Prototypes (`NRTF 0.3.0` — Track B, Non-Canonical)
- **Compact Single-Stream Spans:** Uses precompiled `_SPAN_RE` (`exact` mode) to emit whole words, punctuation, numeric runs, or grouped whitespace directly as single token IDs (`[BOS]`, `[EOS]`, `<unk>` plus bounded `max_vocab_size >= 259` where slots 3..258 reserve `<0x00>.. <0xff>` byte tokens).
- **Collision Guard & Targeted `<unk>`:** Literal strings matching `<0x..>` or `<esc:...>` are escaped via `<esc:...>` so user text cannot forge byte tokens; decoder maps IDs through precomputed `_id_to_bytes` lookup tables (`22.28 MB/s` raw-byte decode on Stdlib) and isolates invalid UTF-8 sequences strictly per `<unk>` slot rather than masking valid spans.

---

## Quick Installation & Verification (`Python >= 3.10`, zero external dependencies)

All Phase 7 and Phase 8 packages have zero third-party runtime dependencies. In a fresh Python 3.10+ virtual environment:

```powershell
# Recommended: install patched RTF v0.4.1 and/or non-canonical NRTF v0.3.1* (backward-compatible with 0.4.0 / 0.3.0*)
pip install --no-deps ./rtf_engineering/rtf_v0_4_1
pip install --no-deps ./experimental/nrtf-aww-cleanroom-v0_3_1
```

Quick API smoke test (verified in clean Python 3.12 venv):

```python
from rtf_v4 import RTFTokenizerV4
from nrtf_v3 import AwwCleanroomTokenizerV3, AwwTokenizerConfigV3, CANONICAL_STATUS

corpus = ["def add(a, b):\n    return a + b\n", "x = 42  # total\n"]
sample = "def mul(x, y):\n    # café\x00test\n    return x * y\n"

# RTF v0.4.0 (strict [T, R, V] + byte-exact SHA-256 reconstruction)
rtf_tok = RTFTokenizerV4(
    kind="atoms_v4", min_freq=1, byte_fallback=True,
    preserve_whitespace=True, split_subwords="fallback",
).fit_texts(corpus)
ids_rtf = rtf_tok.encode_text(sample)
assert rtf_tok.decode_bytes(ids_rtf, strict=True) == sample.encode("utf-8")

# NRTF v0.3.0 (non-canonical compact prototype, max_vocab_size >= 259)
nrtf_tok = AwwCleanroomTokenizerV3(
    AwwTokenizerConfigV3(min_freq=1, max_vocab_size=512)
).fit(corpus)
ids_nrtf = nrtf_tok.encode(sample)
assert nrtf_tok.decode_bytes(ids_nrtf) == sample.encode("utf-8")
assert CANONICAL_STATUS == "NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0"
```

See **[`INSTALL_AND_QUICKSTART.md`](INSTALL_AND_QUICKSTART.md)** for full save/load, raw-byte API, and troubleshooting details.

---

## Running Package Tests

```powershell
pytest rtf_engineering/rtf_v0_3_0/tests -q              # 5 passed
pytest rtf_engineering/rtf_v0_4_0/tests -q              # 5 passed
pytest rtf_engineering/rtf_v0_4_1/tests -q              # 6 passed
pytest experimental/nrtf-aww-cleanroom-v0_2_0/tests -q  # 5 passed
pytest experimental/nrtf-aww-cleanroom-v0_3_0/tests -q  # 4 passed
pytest experimental/nrtf-aww-cleanroom-v0_3_1/tests -q  # 7 passed
```

See [`docs/final_technical_audit/`](docs/final_technical_audit/) for the full defect register (`TOKENIZER_DEFECT_REGISTER.csv`), remediation report (`TOKENIZER_DEFECT_REMEDIATION_REPORT.md`), and regression results.

See [`docs/phase10_audit_summary/`](docs/phase10_audit_summary/) for the Phase 10 final decision, publication-readiness assessment, and review errata (`RESEARCH_EVIDENCE_AUDIT_COMPLETE_WITH_LIMITATIONS`; full evidence & charts live in `TBAF-Evidence` and `TBAF-Benchmarking`).

*(Historical `rtf_published/relational-token-framework/` and `experimental/nrtf-aww-cleanroom-prototype/` retain their original release tests and manifests untouched.)*

---

## Known Limitations & Trade-Offs

- **Pure-Python Speed & `[T, R, V]` Sequence Length:** `RTF 0.4.0` recovers `3.05x` raw-byte decode speed (`12.73 MB/s`) and `1.97x` encode speed (`5.23 MB/s`) vs `0.3.0`, and cuts Stdlib expansion to `0.6975 tok/B`, yet `[T, R, V]` triples inherently produce longer streams (`+168.5%` tokens vs lossy `0.2.1`, ~`2x` longer than `BPE_2K`) and remain slower than native Rust/C BPE engines.
- **Fit/Encode Memory Trade-Off (`tracemalloc`):** Precomputed byte/token lookup tables increased `RTF 0.4.0` Stdlib `fit_peak_mb` (`9.60 -> 20.19 MiB`) and `encode_peak_mb` (`12.09 -> 13.78 MiB`).
- **Scope of Zero-OOV & LM Evidence:** `0.00%` OOV holds only via byte-level fallback on defined UTF-8/byte corpora (`GSM8K`, `CPython Stdlib`, `MBPP`); Phase 8 bounded GPU LM checks (`n=3`, 600 steps) ran on `CPython Stdlib` only (`GSM8K`/`MBPP` Phase 8 LM not measured) and do not establish general BPE superiority.

---

## Related Repositories & Navigation

- **Cross-Repository Map:** [`REPOSITORY_NAVIGATION.md`](REPOSITORY_NAVIGATION.md)
- **Version Governance:** [`PHASE7_PHASE8_VERSION_GOVERNANCE.md`](PHASE7_PHASE8_VERSION_GOVERNANCE.md)
- **Research Evidence & Audits:** [`Done-2005/TBAF-Evidence`](https://github.com/Done-2005/TBAF-Evidence)
- **Benchmarks & Comparative Charts:** [`Done-2005/TBAF-Benchmarking`](https://github.com/Done-2005/TBAF-Benchmarking)
