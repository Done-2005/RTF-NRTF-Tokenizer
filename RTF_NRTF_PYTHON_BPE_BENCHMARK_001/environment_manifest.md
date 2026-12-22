# Environment and Runtime Manifest — `RTF_NRTF_PYTHON_BPE_BENCHMARK_001`

**Date:** 2026-12-22  
**Status:** Frozen read-only benchmark environment record.

---

## 1. Host Hardware & Operating System (Matched to Frozen Rust Baseline)

| Item | Value |
|---|---|
| Operating System | Microsoft Windows 11 Home Single Language, Version `10.0.26300` (Build `26300`, 64-bit) |
| Host Hardware | Micro-Star International Co., Ltd. `Thin 15 B13UDX` |
| CPU | 13th Gen Intel(R) Core(TM) `i5-13420H` (8 cores / 12 logical processors, 2100 MHz nominal) |
| RAM | `16,869,146,624` bytes (`15.71 GiB`) |

## 2. Python Runtime & Dependencies

| Item | Value |
|---|---|
| Python Executable | Isolated scratch virtualenv (`venv_py_bpe0233`, outside repository and system site-packages) |
| Python Version | `3.12.10 (tags/v3.12.10:0cc8128, Apr 8 2025, 12:21:36) [MSC v.1943 64 bit (AMD64)]` |
| `tokenizers` (venv) | `0.23.3` (matches Phase 6 `phase6_prereg_locked.json`; PyO3 bindings over HuggingFace Rust core) |
| Host system `tokenizers` (untouched) | `1.0.0` (unreleased reworked API incompatible with Phase 6 `Bpe2kArm`; NOT modified) |
| `RTF 0.4.1` dependencies | Python standard library only (`re`, `json`, `hashlib`, `pathlib`) |
| `NRTF 0.3.1*` dependencies | Python standard library only (`re`, `unicodedata`, `collections`, `json`, `hashlib`, `pathlib`) |
| Python GC configuration | **Default enabled** (`enabled=True`, `thresholds=(700, 10, 10)`); NOT disabled during timing |
| Threading / parallelism | Single-threaded sequential per-document loop during encode/decode timing (`BpeTrainer` uses internal rayon during separate `fit_seconds` only) |

## 3. Exact Python Source Files (Read-Only, Unmodified)

| Arm | Source Path | SHA-256 |
|---|---|---|
| `RTF_0_4_1_PYTHON` | `RTF-NRTF-Tokenizer/rtf_engineering/rtf_v0_4_1/src/rtf_v4/tokenizer.py` | `7fd026f234e41f11d9e1b6f2c9a3944b595c44838c7d72a7ac893dea352b1035` |
| `NRTF_0_3_1_PYTHON` | `RTF-NRTF-Tokenizer/experimental/nrtf-aww-cleanroom-v0_3_1/src/nrtf_v3/tokenizer.py` | `0f54f56f54ce886106ddf6ad815318d20ad9386f3a8d27a245e3deabbedd7ae3` |
| `BPE_2K_PYTHON` recipe | `TBAF_PHASE6_CONFIRMATORY_VALIDATION_001/scripts/benchmark_tokenizers.py` | `62fb09dcb5442f510bef45ae8ef7a07c15966e70ecc4a656ecba8da0d77d4d4a` |

## 4. Datasets (Exact SHA-256 Match Verified Against Frozen Rust Benchmark)

| Dataset | Split | Docs | UTF-8 Bytes | SHA-256 |
|---|---|---:|---:|---|
| `gsm8k_main` | train | 6,726 | 3,644,058 | `a502e087d6b5daa6376cccfcc7fbf7039adfcc97766965a48ac47a7b019111bc` |
| `gsm8k_main` | test | 1,319 | 729,560 | `99a71b6709c3d63bc573928078bb1b0cfcaff4caaa55f99dbf4d4c92110136f2` |
| `cpython_stdlib` | train | 1,276 | 8,666,242 | `a7b34fdf5bb81c931b5917c7f1ab37098a6dac988b829b294c5493e16c0fa25b` |
| `cpython_stdlib` | test | 179 | 1,301,038 | `b10567ecbc8557b9c89e2d8ac7b3da3abccbb548e5f5c666cd655bd98fbf9dd2` |
| `mbpp_sanitized` | train | 120 | 58,551 | `84e23cea36eb76493716cfdc260c79485ddf21f6b16d321acea976f0ffa2801a` |
| `mbpp_sanitized` | test | 257 | 119,956 | `9dc898911fd047f67d6767696d5d5455dec05610ad9200f60fefc330c56bf1f3` |

## 5. Observed Python Garbage-Collection Deltas (Measured During 10 Repeats)

| Dataset / Tokenizer | Encode GC Delta `[gen0, gen1, gen2]` | Decode GC Delta `[gen0, gen1, gen2]` |
|---|---|---|
| `gsm8k_main / RTF_0_4_1_PYTHON` | `[14, 1, 1]` | `[0, 0, 0]` |
| `gsm8k_main / NRTF_0_3_1_PYTHON` | `[11, 0, 0]` | `[0, 0, 0]` |
| `gsm8k_main / BPE_2K_PYTHON` | `[10, 1, 0]` | `[0, 0, 0]` |
| `cpython_stdlib / RTF_0_4_1_PYTHON` | `[110, 10, 0]` | `[0, 0, 0]` |
| `cpython_stdlib / NRTF_0_3_1_PYTHON` | `[0, 0, 0]` | `[0, 0, 0]` |
| `cpython_stdlib / BPE_2K_PYTHON` | `[1, 0, 0]` | `[0, 0, 0]` |
| `mbpp_sanitized / RTF_0_4_1_PYTHON` | `[1, 0, 0]` | `[0, 0, 0]` |
| `mbpp_sanitized / NRTF_0_3_1_PYTHON` | `[1, 0, 0]` | `[0, 0, 0]` |
| `mbpp_sanitized / BPE_2K_PYTHON` | `[1, 0, 0]` | `[0, 0, 0]` |

## 6. Frozen Reference Baseline

- **Rust benchmark package:** `RTF_NRTF_RUST_BPE_BENCHMARK_001` (`Done-2005/RTF-NRTF-Tokenizer@0e890075a12c56f617df6be61b3abb2a5ea4dd5f`)
- **Exact command executed:**
  ```powershell
  & "C:\Users\Done m s\.gemini\antigravity\brain\c49499cb-186c-40cb-abb0-3ba4a7a6aea9\scratch\venv_py_bpe0233\Scripts\python.exe" "C:\Users\Done m s\RTF-V5\RTF_NRTF_PYTHON_BPE_BENCHMARK_001\run_python_benchmark.py"
  ```
- **Exit code:** `0` (`Duration: 2m13s`).
