# Implementation and Configuration Manifest — BPE Comparison 001

**Campaign ID:** `RTF_NRTF_RUST_BPE_BENCHMARK_001`  
**Date:** 2026-12-22  
**Status:** Bounded, read-only-preserving Rust benchmark complete. No LM training, no inference, no BPB experiments, no architecture changes, no Git commits/pushes, no Phase 9 activity.  
**Governance:** `RTF 0.2.1` remains the canonical published version. `NRTF 0.3.1*` (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1`) remains a non-canonical internal prototype (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`). `RTF 0.4.1` is an isolated Rust port of the bounded Phase 8 patch line.

---

## 1. Environment and Toolchain

| Item | Value |
|---|---|
| Operating System | Microsoft Windows 11 Home Single Language, Version `10.0.26300` (Build `26300`, 64-bit) |
| Host Hardware | Micro-Star International Co., Ltd. `Thin 15 B13UDX` |
| CPU | 13th Gen Intel(R) Core(TM) `i5-13420H` (8 cores / 12 logical processors, 2100 MHz nominal) |
| RAM | `16,869,146,624` bytes (`15.71 GiB`) |
| Rust Compiler | `rustc 1.100.1 (20ddd0171 2026-11-25)` (`stable-x86_64-pc-windows-gnu`) |
| Cargo | `cargo 1.100.1 (3acc79c0c 2026-11-05)` |
| Linker Flag | `rustflags = ["-C", "link-self-contained=yes"]` (bundled self-contained GNU linker; avoids WinLibs `ld.exe` space-in-path bug) |
| `dlltool.exe` | WinLibs `BrechtSanders.WinLibs.POSIX.UCRT` `16.2.0-14.0.0-r3` (appended at end of `PATH` solely for `getrandom` import library generation) |
| Release Profile | `opt-level = 3`, `lto = "thin"`, `codegen-units = 1` |
| Python (read-only ref check / chart only) | Python `3.12.10` (`matplotlib 3.11.2`) |

---

## 2. Workspace Isolation & Preservation Guarantee

The three tokenizers were benchmarked from a new isolated sub-workspace:

`C:\Users\Done m s\RTF-V5\RTF_NRTF_RUST_ACCEL_001\bpe_comparison_001\`

Existing files kept **100% unmodified**:
- Historical Phase 6, Phase 7, Phase 8, and Phase 10 directories and results
- Existing Python tokenizer packages (`packages/relational_token_framework/`, `NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/`, `TBAF_PHASE8_FINAL_CLOSURE_001/packages/`)
- Existing Rust crates & outputs (`RTF_NRTF_RUST_ACCEL_001/Cargo.toml`, `Cargo.lock`, `rtf_v4_rs/`, `nrtf_v3_rs/`, `bench_cli/`, `results/`)

### Crate Dependency Topology

- `rtf_v4_rs` (`0.4.1`, path dep `../../rtf_v4_rs`, read-only): `regex`, `serde`, `serde_json`, `sha2`
- `nrtf_v3_rs` (`0.3.1`, path dep `../../nrtf_v3_rs`, read-only): `regex`, `serde`, `serde_json`, `sha2`
- `bpe_2k_rs` (`0.23.2`, path dep `../bpe_2k_rs`, new independent crate): `tokenizers = "=0.23.2"` (`default-features = false, features = ["fancy-regex"]`), `serde_json`
- `bpe_bench_cli` (`0.1.0`): invokes all three independent crates sequentially in one release binary

Key locked dependency versions (`bpe_comparison_001/Cargo.lock`):
- `tokenizers = "0.23.2"`
- `fancy-regex = "0.17.0"`
- `regex = "1.13.2"`
- `daachorse = "3.0.3"`
- `ahash = "0.8.17"`
- `serde = "1.0.230"`
- `serde_json = "1.0.157"`
- `sha2 = "0.10.9"`

---

## 3. Tokenizer Configurations & Provenance

### 3.1 `RTF_0_4_1_RUST` (`rtf_v4_rs`)
- **Provenance:** Independent Rust port of `RTF 0.4.1` (bounded Phase 8 patch line preserving strict `[T, R, V]` stream architecture and byte-exact reconstruction via `R:UTF8_BYTE` + `V:B_xx`).
- **Config:** `RtfConfig::default()` (`byte_fallback = true`, structured `[T, R, V]` stream with domain tag `T:`, role tags `R:`, value atoms `V:`, trailing `EOS`).
- **Decode mode used in benchmark:** `rtf.decode_bytes(ids, stop_at_eos=true, strict=true)` (strict grammar validation enabled, matching NRTF strictness; note: `strict=true` allocates an intermediate `effective` vector and validates `[T,R,V]` pairing in two passes, making CPython decode slower than the `strict=false` fast path used in the earlier standalone `RTF_NRTF_RUST_ACCEL_001/results/` run).
- **Known parity note vs Python `RTF 0.4.1`:** `cpython_stdlib` `vocab_size` is `38,515` in Rust vs `38,496` in Python (+19 unused entries); encoded test tokens (`907,422`), `tok/B` (`0.6975`), and fallback count (`42,923`) match identically.
- **Fallback semantics:** `fallback_count` counts `V:B_xx` byte-value atoms only. Because every unseen byte emits a 2-token `(R:UTF8_BYTE, V:B_xx)` pair, **`effective_pair_fallback_count = 2 × fallback_count`**.

### 3.2 `NRTF_0_3_1_RUST` (`nrtf_v3_rs`)
- **Governance:** `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1` (non-canonical; `G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).
- **Config:** `AwwTokenizerConfigV3::default()` (flat span stream, `byte_fallback = true`, `max_vocab = 8,192`, trailing `EOS`, no `T:`/`R:` tags).
- **Decode mode used in benchmark:** `nrtf.decode_bytes(ids, skip_special=true, stop_at_eos=true, on_unk_strict=true)`.
- **Fallback semantics:** Each unseen byte emits a single `<0xXX>` token (1 token per fallback byte; `effective_pair_fallback_count == fallback_count`).

### 3.3 `BPE_2K_RUST` (`bpe_2k_rs`)
- **Provenance:** Reproduces the exact Phase 6 `Bpe2kArm` recipe from `TBAF_PHASE6_CONFIRMATORY_VALIDATION_001/scripts/benchmark_tokenizers.py` (lines 85–115).
- **Note on Python `tokenizers` version mismatch & recovery:** `phase6_prereg_locked.json` specifies HuggingFace `tokenizers 0.23.3`. The host Python environment currently has an unreleased `tokenizers 1.0.0` wheel whose `tokenizers.pre_tokenizers.ByteLevel` import path breaks the legacy Python script. On crates.io, `0.23.3` does not exist; `tokenizers = "=0.23.2"` (the corresponding Rust crate release) was used instead.
- **Feature flag disclosure:** Built with `default-features = false, features = ["fancy-regex"]` (pure-Rust regex engine instead of C `onig`, and without `esaxx-rs/cpp` or `progressbar`) to build cleanly under self-contained GNU linking on Windows without C/C++ path-space linker issues.
- **Exact configuration:**
  - Model: `BPE::default()`
  - Pre-tokenizer: `ByteLevel::new(add_prefix_space=false, trim_offsets=true, use_regex=true)`
  - Decoder: `ByteLevel::default()`
  - Trainer: `BpeTrainerBuilder` with `vocab_size = 2048`, `min_frequency = 2`, `special_tokens = ["<pad>", "<unk>", "<bos>", "<eos>"]` (`PAD=0, UNK=1, BOS=2, EOS=3`), `initial_alphabet = ByteLevel::alphabet()`, `show_progress = false`
  - Encode: `[BOS] + tok.encode(text, false).ids + [EOS]`
  - Decode: drop `{PAD, UNK, BOS, EOS}`, then `tok.decode(&clean, false)` (UTF-8 validated `String`)
- **Exact Phase 6 Parity Gate (pre-benchmark verification, saved in `bpe_2k_parity_check.json`):**
  - `gsm8k_main`: `V = 2,048 / 2,048`, `test_tokens = 252,689 / 252,689`, **`0` chunk mismatches** across all `1,529` Phase 6 `encoded_splits.pkl` test chunks, `1,319 / 1,319` byte-exact.
  - `cpython_stdlib`: `V = 2,048 / 2,048`, `test_tokens = 429,391 / 429,391`, **`0` chunk mismatches** across all `1,764` Phase 6 `encoded_splits.pkl` test chunks, `179 / 179` byte-exact.
  - `mbpp_sanitized`: `V = 1,880 / 1,880`, `test_tokens = 49,402 / 49,402` (verified against `tokenizer_benchmark_results.json`; no `encoded_splits.pkl` retained for MBPP), `257 / 257` byte-exact.
- **Saved snapshots:** `snapshots/bpe_2k_gsm8k_main_tokenizer.json`, `snapshots/bpe_2k_cpython_stdlib_tokenizer.json`, `snapshots/bpe_2k_mbpp_sanitized_tokenizer.json`.
- **Fallback semantics:** No separate fallback mechanism (`0` fallback-tagged tokens, `0` `<unk>`). All 256 byte values are in the initial `ByteLevel` alphabet; single-byte tokens are native vocabulary entries rather than fallback-tagged tokens.

---

## 4. Datasets (Exact SHA-256 Verification)

Root: `C:\Users\Done m s\RTF-V5\TBAF_PHASE6_CONFIRMATORY_VALIDATION_001\datasets_prepared\`

| Dataset | Split | Docs | UTF-8 Bytes | UTF-8 Chars | SHA-256 |
|---|---|---:|---:|---:|---|
| `gsm8k_main` | train | 6,726 | 3,644,058 | — | `a502e087d6b5daa6376cccfcc7fbf7039adfcc97766965a48ac47a7b019111bc` |
| `gsm8k_main` | test | 1,319 | 729,560 | 729,080 | `99a71b6709c3d63bc573928078bb1b0cfcaff4caaa55f99dbf4d4c92110136f2` |
| `cpython_stdlib` | train | 1,276 | 8,666,242 | — | `a7b34fdf5bb81c931b5917c7f1ab37098a6dac988b829b294c5493e16c0fa25b` |
| `cpython_stdlib` | test | 179 | 1,301,038 | 1,301,028 | `b10567ecbc8557b9c89e2d8ac7b3da3abccbb548e5f5c666cd655bd98fbf9dd2` |
| `mbpp_sanitized` | train | 120 | 58,551 | — | `84e23cea36eb76493716cfdc260c79485ddf21f6b16d321acea976f0ffa2801a` |
| `mbpp_sanitized` | test | 257 | 119,956 | 119,952 | `9dc898911fd047f67d6767696d5d5455dec05610ad9200f60fefc330c56bf1f3` |
| **Test Total** | **test** | **1,755** | **2,150,554** | **2,150,060** | Identical ordering & bytes across all 3 arms |

---

## 5. Benchmark Protocol & Exact Commands

- **Warmup:** 2 full-split passes per (dataset, tokenizer, operation)
- **Measured repetitions:** 10 full-split passes per (dataset, tokenizer, operation) = 180 timed rows
- **Execution loop:** Identical single-threaded sequential per-document loop across all 3 tokenizers (no `encode_batch` / `rayon` multi-threading during timed encode/decode; note `tokenizers` `BpeTrainer` uses internal rayon parallelism during `fit`, which is reported separately as `fit_seconds`)
- **Throughput formula:** Decimal `MB/s = utf8_bytes / 1_000_000.0 / elapsed_s` (never binary `MiB/s`)
- **Anti-DCE & verification:** Returned `Vec` buffers are passed to `std::hint::black_box(&buf)`. After stopping the timer on each repeat, encode repeats are verified via SHA-256 against the reference encoded token stream, and decode repeats are verified byte-for-byte against original UTF-8 bytes.
- **Fit/build time:** Measured once during initial fitting and reported separately from encode/decode timing.

### Exact Commands Executed

```powershell
# 1. Build & run Phase 6 BPE_2K exact parity gate
$dlltool = Get-ChildItem -Path "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter "dlltool.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
$winlibs_bin = Split-Path $dlltool.FullName -Parent
$env:PATH = "$env:USERPROFILE\.cargo\bin;$env:SystemRoot\System32;$env:SystemRoot;$winlibs_bin"
Set-Location "C:\Users\Done m s\RTF-V5\RTF_NRTF_RUST_ACCEL_001\bpe_comparison_001"
cargo build --release
.\target\release\bpe_bench_cli.exe --verify-only

# 2. Execute full unified 3-tokenizer release benchmark
Set-Location "C:\Users\Done m s\RTF-V5\RTF_NRTF_RUST_ACCEL_001\bpe_comparison_001"
.\target\release\bpe_bench_cli.exe
```

No failures occurred during the final build, parity verification, or benchmark run (exit code `0`). Two earlier intermediate compile attempts resolved: (1) adding WinLibs `dlltool.exe` to the end of `PATH` for `getrandom`, and (2) specializing `TokenizerImpl<BPE, ...>` + converting `ByteLevel::alphabet()` from `AHashSet<char>` to `std::collections::HashSet<char>`.
