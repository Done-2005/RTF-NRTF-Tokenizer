# Publication README — `RTF_NRTF_PYTHON_BPE_BENCHMARK_001`

**Package Type:** Frozen, standalone research evidence package (read-only snapshot of completed Python benchmark)  
**Benchmark Date:** 2026-12-22  
**Target Repository (NOT YET PUSHED):** `Done-2005/RTF-NRTF-Tokenizer`  
**Frozen Rust Reference:** `RTF_NRTF_RUST_BPE_BENCHMARK_001` (commit `0e890075a12c56f617df6be61b3abb2a5ea4dd5f`)  
**Status:** Prepared locally for owner review. **Not pushed to GitHub.** No tokenizer is promoted to canonical status. Phase 9 remains unauthorized and Phase 11 has not been started.

---

## 1. Benchmark Purpose

`RTF_NRTF_PYTHON_BPE_BENCHMARK_001` evaluates the actual Python implementations of **RTF 0.4.1**, **NRTF 0.3.1\***, and **BPE_2K** under the same hardware, datasets, document ordering, warmup/repeat counts, and decimal `MB/s` definitions as the frozen Rust benchmark `RTF_NRTF_RUST_BPE_BENCHMARK_001`.

---

## 2. Implementations & Versions

1. **RTF 0.4.1 Python (`RTF_0_4_1_PYTHON`)** — `rtf_engineering/rtf_v0_4_1/src/rtf_v4/tokenizer.py` (`RTFTokenizerV4`, pure Python stdlib). *`RTF 0.2.1` remains canonical.*
2. **NRTF 0.3.1\* Python (`NRTF_0_3_1_PYTHON`)** — `experimental/nrtf-aww-cleanroom-v0_3_1/src/nrtf_v3/tokenizer.py` (`AwwCleanroomTokenizerV3`, pure Python stdlib). *Remains a **noncanonical internal prototype** (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).*
3. **BPE_2K Python (`BPE_2K_PYTHON`)** — Exact Phase 6 `Bpe2kArm` recipe (`TBAF_PHASE6_CONFIRMATORY_VALIDATION_001/scripts/benchmark_tokenizers.py`) using HuggingFace **`tokenizers==0.23.3`** inside an isolated scratch virtualenv. *Important:* `BPE_2K` is **not** pure Python — it invokes HuggingFace's Rust `tokenizers` core via PyO3 bindings (`onig` backend vs. Rust benchmark's `0.23.2` `fancy-regex`).

---

## 3. Environment & Dataset Coverage

- **Host:** MSI Thin 15 B13UDX, 13th Gen Intel Core `i5-13420H` (8 cores / 12 logical processors), `15.71 GiB` RAM, Windows 11 (`10.0.26300`).
- **Python Runtime:** `Python 3.12.10` (`venv_py_bpe0233`), `tokenizers 0.23.3`, **default GC enabled** (`thresholds=(700, 10, 10)`), single-threaded per-document loop, `warmup=2`, `repeats=10`, decimal `MB/s`.
- **Datasets (identical SHA-256 & ordering to Rust reference):**
  - `gsm8k_main`: `1,319` test docs (`729,560` bytes)
  - `cpython_stdlib`: `179` test docs (`1,301,038` bytes)
  - `mbpp_sanitized`: `257` test docs (`119,956` bytes)
  - **Total:** `1,755` test docs (`2,150,554` bytes)

---

## 4. Main Throughput & Token-Efficiency Results

| Dataset | Family | Enc Py → Rs (MB/s) | Rust Enc Speedup | Dec Py → Rs (MB/s) | Rust Dec Speedup | Tokens (`tok/B`) |
|---|---|---:|---:|---:|---:|---:|
| `gsm8k_main` | `RTF_0_4_1` | `0.70 → 10.12` | `14.53×` | `2.01 → 158.54` | `78.73×` | `709,176` (`0.9721`) |
| `gsm8k_main` | `NRTF_0_3_1*` | `4.21 → 34.58` | `8.22×` | `5.51 → 277.67` | `50.38×` | `371,941` (`0.5098`) |
| `gsm8k_main` | `BPE_2K`† | `0.80 → 3.59` | `4.48×` | `3.82 → 24.87` | `6.51×` | `252,689` (`0.3464`) |
| `cpython_stdlib` | `RTF_0_4_1` | `1.66 → 28.02` | `16.91×` | `2.86 → 91.97` | `32.18×` | `907,422` (`0.6975`) |
| `cpython_stdlib` | `NRTF_0_3_1*` | `3.75 → 44.78` | `11.94×` | `6.36 → 399.31` | `62.78×` | `526,495` (`0.4047`) |
| `cpython_stdlib` | `BPE_2K`† | `0.93 → 3.49` | `3.76×` | `5.24 → 29.50` | `5.64×` | `429,391` (`0.3300`) |
| `mbpp_sanitized` | `RTF_0_4_1` | `1.11 → 16.41` | `14.80×` | `2.02 → 173.85` | `86.26×` | `146,672` (`1.2227`) |
| `mbpp_sanitized` | `NRTF_0_3_1*` | `3.53 → 34.29` | `9.72×` | `5.47 → 371.07` | `67.86×` | `75,097` (`0.6260`) |
| `mbpp_sanitized` | `BPE_2K`† | `0.95 → 2.88` | `3.03×` | `4.01 → 22.54` | `5.62×` | `49,402` (`0.4118`) |

† `BPE_2K` calls HuggingFace's Rust core via PyO3 (`0.23.3`, `onig`) vs. Rust crate (`0.23.2`, `fancy-regex`).

- Token counts match **`9 / 9`** identically between Python and Rust.
- `BPE_2K` produces the fewest tokens across all 3 datasets; `NRTF 0.3.1*` has the highest measured encode and decode throughput in both Python and Rust.
- Notable cross-language reversal: in Rust, `RTF_0_4_1_RUST` beat `BPE_2K_RUST` on all 6 cells; in Python, PyO3-backed `BPE_2K_PYTHON` beat pure-Python `RTF_0_4_1_PYTHON` on decode across all 3 datasets and on `gsm8k_main` encode.

---

## 5. Verification Results

- **Original `SHA256_MANIFEST.txt`:** **`17 / 17`** verified, `0` mismatches (all 18 original files preserved byte-for-byte; this `PUBLICATION_README.md` is added outside the original manifest).
- **Exact byte + SHA-256 reconstruction:** **`5,265 / 5,265`** (`100.0000%`, `0` mismatches).
- **Repeated-run determinism:** **`180 / 180`** timing rows (`0` failures).
- **Token-ID SHA-256 parity vs. Rust:** **`8 / 9`** exact match; **`1 / 9`** non-match (`cpython_stdlib / RTF_0_4_1`).
- **`BPE_2K_PYTHON` vs. Phase 6 cache:** `0 / 1,529` GSM8K and `0 / 1,764` CPython chunk mismatches; exact `V = 1,880`, `49,402` tokens MBPP.

---

## 6. Two Outstanding Discrepancies & Known Limitations

1. **`cpython_stdlib / RTF_0_4_1` vocabulary & token-ID mismatch:** Rust vocabulary has `38,515` entries vs. Python `38,496` (**`+19` Rust-only rare Unicode entries, `0` Python-only**), shifting downstream token IDs (`ref_encoded_sha256` differs) while keeping test token count (`907,422`), fallback count (`42,923`), and byte reconstruction (`179/179`) identical. Investigated separately in `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001/`.
2. **`BPE_2K` literal special-token round-trip failure & `str`-only API:** `Bpe2kArm` drops literal `"<pad>"`, `"<unk>"`, `"<bos>"`, `"<eos>"` text during decode (`exact_bytes=false`) because it strips special token IDs `{0, 1, 2, 3}`, and its `str`-only API does not accept arbitrary invalid UTF-8 bytes. Investigated separately in `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001/`.
3. **Methodological limitations:** `BPE_2K` is PyO3 Rust-core vs. Rust crate (`onig` vs. `fancy-regex`), not pure Python vs. Rust; `RTF_0_4_1` used `strict=true` decoding (separate `strict=false` diagnostic in `diagnostic_rtf_strict_false.csv`); `cpython_stdlib / RTF_0_4_1_PYTHON` triggered `[110, 10, 0]` GC collections during encoding; no LM/BPB quality is measured; no universal superiority or canonical promotion is claimed.
