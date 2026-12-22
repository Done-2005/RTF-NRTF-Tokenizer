# Implementation Equivalence Report — `RTF_NRTF_PYTHON_BPE_BENCHMARK_001`

**Date:** 2026-12-22  
**Status:** Completed **prior to** running timed Python benchmarks.  
**Reference Baseline:** Frozen Rust benchmark `RTF_NRTF_RUST_BPE_BENCHMARK_001` (`Done-2005/RTF-NRTF-Tokenizer@0e890075a12c56f617df6be61b3abb2a5ea4dd5f`).

---

## 1. Executive Classification Summary

| Tokenizer Family | Python Implementation Located | Rust Reference Crate | Language Nature | Equivalence Classification |
|---|---|---|---|---|
| **RTF 0.4.1** | `rtf_engineering/rtf_v0_4_1/src/rtf_v4/tokenizer.py` (`RTFTokenizerV4`, SHA-256 `7fd026f2…`) | `rtf_v4_rs` (`0.4.1`) | **True pure Python stdlib vs. true pure Rust** | **EQUIVALENT (with minor vocab-count note on CPython: `38,496` vs `38,515`, +19 unused entries; `0` test token-count diff)** |
| **NRTF 0.3.1\*** | `experimental/nrtf-aww-cleanroom-v0_3_1/src/nrtf_v3/tokenizer.py` (`AwwCleanroomTokenizerV3`, SHA-256 `0f54f56f…`) | `nrtf_v3_rs` (`0.3.1`) | **True pure Python stdlib vs. true pure Rust** | **EQUIVALENT (exact `V` and exact test token counts on all 3 datasets; token-ID SHA-256 verified in benchmark run)** |
| **BPE_2K** | `TBAF_PHASE6_CONFIRMATORY_VALIDATION_001/scripts/benchmark_tokenizers.py` (`Bpe2kArm`, SHA-256 `62fb09dc…`) using **`tokenizers==0.23.3`** | `bpe_2k_rs` (`tokenizers = "=0.23.2"`, `fancy-regex`) | **NOT pure Python** — Rust core library called via PyO3 Python bindings vs. Rust crate directly | **LIMITED AS LANGUAGE BENCHMARK (measures Python binding/wrapper overhead + `onig` vs `fancy-regex` feature difference, NOT pure-Python vs. Rust BPE)** |

*Governance reminder:* `RTF 0.2.1` remains canonical. `NRTF 0.3.1*` (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1`) remains a non-canonical internal prototype (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).

---

## 2. Missing / Incompatible Host Dependency Finding (`BPE_2K`)

- The host system Python (`C:\Users\Done m s\AppData\Local\Programs\Python\Python312\python.exe`, `3.12.10`) currently has an **unreleased `tokenizers 1.0.0`** wheel (`"Reworked tokenizers Python bindings, over the pipeline encode path (not for release yet)"`), which removed `tokenizers.pre_tokenizers.ByteLevel`, `tokenizers.trainers`, and `Tokenizer.get_vocab_size()`. It breaks the actual Phase 6 `Bpe2kArm`.
- None of the 7 pre-existing project virtualenvs contain `tokenizers`.
- **No host package or existing venv was modified.** Instead, an isolated temporary scratch virtualenv (`venv_py_bpe0233`, Python `3.12.10`) was created outside the repository with `tokenizers==0.23.3` (matching `phase6_prereg_locked.json` verbatim). All three Python arms execute inside this identical clean `Python 3.12.10` runtime.
- *Explicit non-substitution note:* `TOKENIZER_PAPER_BENCH_001/scripts/bpe_tokenizer.py` (a pure-Python `ByteBpeTokenizer` with `SPECIALS=(<pad>,<unk>,<eos>)`, no `<bos>`, no `ByteLevel` regex pre-tokenizer) is **not** equivalent to Phase 6 `BPE_2K` and was **not** substituted.

---

## 3. Detailed Implementation Comparison

### 3.1 RTF 0.4.1 (`RTFTokenizerV4` vs. `rtf_v4_rs`)

| Dimension | Python (`rtf_v4/tokenizer.py`, v0.4.1) | Rust (`rtf_v4_rs`, v0.4.1) | Difference / Note |
|---|---|---|---|
| Algorithm & version | `atoms_v4`, `__version__ = "0.4.1"` | `RtfKind::AtomsV4`, `VERSION = "0.4.1"` | Identical design |
| Vocab construction | `SPECIALS` (`<pad>=0, <unk>=1, <eos>=2`) + sorted `always_keep` (`T:*`, `R:UTF8_BYTE`, `V:B_00..ff`, `R:WHITESPACE`, 17 seeded WS spans, `R:SUBWORD_CONT`, `R:DELIMITER`) + `min_freq=2` freq-sorted `cands` (`R:*` prioritized) | Same rules | Pre-probe: GSM8K `12,050/12,050`, MBPP `1,171/1,171`, CPython **`38,496` vs `38,515`** (+19 unused entries in Rust, likely `str.isalnum()`/`isalpha()`/regex `\b` Unicode boundary difference on training text; `0` test token-count diff) |
| Special tokens | `<pad>=0, <unk>=1, <eos>=2` | `<pad>=0, <unk>=1, <eos>=2` | Identical |
| Normalization | None (raw UTF-8 text; strict lone-surrogate check on `str`) | None (UTF-8 `&str` guaranteed valid) | Identical |
| Regex engine | Python C `re` module (backtracking NFA) | Rust `regex` crate `1.13.2` (linear-time finite automaton) | **Runtime/engine difference** |
| Whitespace | `preserve_whitespace=True`, `_WS_CHUNK_RE` greedy indent chunking | Same | Identical semantics |
| Subword fallback | `split_subwords="fallback"` (`_SUBWORD_RE`, `_LITERAL_PIECE_RE`) | Same | Identical semantics |
| Byte fallback | `R:UTF8_BYTE` + `V:B_xx` (2 tokens per unseen byte) | Same | Identical semantics |
| Strict decode config | `decode_bytes(ids, stop_at_eos=True, strict=True)` (allocates `effective` list, 2-pass pairing check) | `decode_bytes(ids, true, true)` (allocates `effective` Vec, 2-pass pairing check) | Matched! Separate diagnostic run also logs `strict=False` without mixing |
| Dependencies | Python stdlib only (`re`, `json`, `hashlib`, `pathlib`) | `regex`, `serde`, `serde_json`, `sha2` | Pure Python vs. pure Rust |
| Source provenance | `rtf_engineering/rtf_v0_4_1/src/rtf_v4/tokenizer.py` (differs from Phase 8 `v0.4.0` SHA-256 `8a4fb1d3…` by the documented `0.4.1` patch) | Port of `0.4.1` | Exact version match |

### 3.2 NRTF 0.3.1\* (`AwwCleanroomTokenizerV3` vs. `nrtf_v3_rs`)

| Dimension | Python (`nrtf_v3/tokenizer.py`, v0.3.1\*) | Rust (`nrtf_v3_rs`, v0.3.1\*) | Difference / Note |
|---|---|---|---|
| Algorithm & version | `exact_byte_fallback`, `__version__ = "0.3.1"`, `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1` | `NrtfMode::ExactByteFallback`, `VERSION = "0.3.1"`, same status | Identical design |
| Vocab construction | `<pad>=0, <unk>=1, <eos>=2` + 256 `<0x00>..<0xff>` + 21 `_CORE_WS_SEED` + `min_freq=2` capped at `max_vocab_size=8192` | Same rules | Pre-probe: GSM8K `8,192/8,192`, CPython `8,192/8,192`, MBPP `1,063/1,063` (exact match!) |
| Special / escape tokens | `<pad>=0, <unk>=1, <eos>=2`, `<esc>:` collision prefix for literal `<pad>`, `<unk>`, `<eos>`, `<0x..`, `<esc>:` | Identical | Identical |
| Normalization | None in `exact_byte_fallback` mode | None | Identical |
| Regex engine | Python C `re` module | Rust `regex` crate `1.13.2` | **Runtime/engine difference** |
| Subword fallback | `subword_fallback=True` (`_SUBCHUNK_RE`) | Same | Identical semantics |
| Byte fallback | Single `<0xXX>` token per unseen byte (1 token/byte) | Same | Identical semantics |
| Strict decode config | `decode_bytes(ids, skip_special=True, stop_at_eos=True, on_unk="strict")` | `decode_bytes(ids, true, true, true)` | Matched! |
| Dependencies | Python stdlib only (`re`, `unicodedata`, `collections`, `json`, `hashlib`) | `regex`, `serde`, `serde_json`, `sha2` | Pure Python vs. pure Rust |
| Pre-probe token counts | GSM8K `371,941`, CPython `526,495`, MBPP `75,097` | GSM8K `371,941`, CPython `526,495`, MBPP `75,097` | **0 diff across all 3 datasets** |

### 3.3 BPE_2K (`Bpe2kArm` via `tokenizers==0.23.3` vs. `bpe_2k_rs` via `tokenizers==0.23.2`)

| Dimension | Python (`Bpe2kArm`, `tokenizers==0.23.3`) | Rust (`bpe_2k_rs`, `tokenizers==0.23.2`) | Difference / Note |
|---|---|---|---|
| Underlying engine | **Rust** HuggingFace `tokenizers` wheel (`0.23.3`, PyO3 Python bindings) | **Rust** HuggingFace `tokenizers` crate (`0.23.2`) | **NOT a pure-Python vs. Rust comparison!** |
| Regex backend | Wheel default (`onig` C Oniguruma + `esaxx_fast` C++) | `default-features = false, features = ["fancy-regex"]` (pure-Rust regex) | **Dependency/feature confounder** (explicitly documented!) |
| Model / pre-tok / decoder | `BPE()`, `ByteLevel(add_prefix_space=False)`, `ByteLevel()` | `BPE::default()`, `ByteLevel::new(false, true, true)`, `ByteLevel::default()` | Identical behavior |
| Trainer | `vocab_size=2048`, `min_frequency=2`, `special_tokens=["<pad>","<unk>","<bos>","<eos>"]`, `initial_alphabet=ByteLevel.alphabet()` | Identical | Exact Phase 6 parity (`0/3,293` chunk mismatches verified in Rust benchmark; re-verified in Python benchmark) |
| Special tokens | `PAD=0, UNK=1, BOS=2, EOS=3`; encode wraps `[BOS] + ids + [EOS]`; decode strips `{0,1,2,3}` | Identical | Identical |
| Raw invalid UTF-8 bytes | `str`-only input API | `str`-only input API | Both UTF-8 text only |
| Fallback behavior | No fallback tag path; 256 native initial-alphabet bytes (`0` `<unk>`) | Identical | Identical |

---

## 4. Pre-Benchmark Probe Results (RTF 0.4.1 & NRTF 0.3.1\*)

| Dataset | RTF Python V | RTF Rust V | RTF Test Tokens (Py / Rs) | NRTF Python V | NRTF Rust V | NRTF Test Tokens (Py / Rs) |
|---|---:|---:|---|---:|---:|---|
| `gsm8k_main` | `12,050` | `12,050` | `709,176 / 709,176` (`diff=0`) | `8,192` | `8,192` | `371,941 / 371,941` (`diff=0`) |
| `cpython_stdlib` | `38,496` | `38,515` (`+19`) | `907,422 / 907,422` (`diff=0`) | `8,192` | `8,192` | `526,495 / 526,495` (`diff=0`) |
| `mbpp_sanitized` | `1,171` | `1,171` | `146,672 / 146,672` (`diff=0`) | `1,063` | `1,063` | `75,097 / 75,097` (`diff=0`) |

Exact **token-ID SHA-256 parity** (beyond total counts) is checked independently for all 9 (dataset × tokenizer) cells during the benchmark run and reported in `token_id_parity_verification.csv`.

---

## 5. Interpretation Guardrails

1. **`RTF 0.4.1` and `NRTF 0.3.1*`** constitute genuine **pure-Python vs. pure-Rust** implementation comparisons (with Python `re` vs. Rust `regex` noted as part of the standard-library/runtime stack).
2. **`BPE_2K`** compares **HuggingFace's Rust `tokenizers` wheel (`0.23.3`, `onig`) called via Python PyO3** against **the Rust `tokenizers` crate (`0.23.2`, `fancy-regex`) called natively** — **never** present `BPE_2K` ratios as "pure Python vs. Rust."
3. If `RTF 0.4.1` Python and Rust differ in `ref_encoded_sha256` on CPython due to the `+19` unused vocabulary entries shifting downstream token IDs, that must be reported honestly as a **token-ID non-match** even though total token counts and reconstructed bytes match `100%`.
