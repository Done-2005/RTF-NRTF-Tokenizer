# Publication README — `RTF_NRTF_RUST_BPE_BENCHMARK_001`

**Package Type:** Frozen, standalone research evidence package (read-only snapshot of completed benchmark)  
**Benchmark Date:** 2026-12-22  
**Repository:** `Done-2005/RTF-NRTF-Tokenizer`  
**Status:** Preserved for research traceability only. **No tokenizer is promoted to canonical status.** Phase 9 remains unauthorized and Phase 11 has not been started.

---

## 1. What This Benchmark Evaluated

`RTF_NRTF_RUST_BPE_BENCHMARK_001` (*BPE Comparison 001*) is a bounded, reproducible CPU benchmark comparing three independent Rust tokenizer implementations in a single release binary on identical inputs, document ordering, hardware, and timing protocol. It evaluated:

- Single-document encoding and decoding throughput (decimal `MB/s = bytes / 1,000,000 / seconds`).
- Separate fit/build times (`fit_seconds`).
- Token counts, tokens per UTF-8 byte, vocabulary sizes, and held-out vocabulary utilization.
- Exact byte-for-byte SHA-256 reconstruction and repeated-run determinism.
- Pre-benchmark `BPE_2K` token-ID parity against retained Phase 6 reference caches.

No language-model training, inference, BPB evaluation, architecture redesign, or canonical promotion was performed.

---

## 2. Three Evaluated Implementations

1. **RTF 0.4.1 Rust (`RTF_0_4_1_RUST`, crate `rtf_v4_rs`)** — Independent Rust port of the bounded Phase 8 patch line preserving the explicit structured `[T, R, V]` stream and byte-exact reconstruction via `(R:UTF8_BYTE, V:B_xx)` pairs. *Governance note: `RTF 0.2.1` remains the canonical published version.*
2. **NRTF 0.3.1\* Rust (`NRTF_0_3_1_RUST`, crate `nrtf_v3_rs`)** — Independent Rust port of `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1` (flat span stream with single-token `<0xXX>` byte fallbacks and `max_vocab = 8,192`). *Governance note: `NRTF 0.3.1*` remains a **noncanonical internal prototype** (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).*
3. **BPE_2K Rust (`BPE_2K_RUST`, crate `bpe_2k_rs`)** — Reproduction of the Phase 6 `Bpe2kArm` (`ByteLevel` BPE, `vocab_size = 2,048`, `min_frequency = 2`, specials `["<pad>", "<unk>", "<bos>", "<eos>"]`) via HuggingFace Rust crate `tokenizers = "=0.23.2"` compiled with `default-features = false, features = ["fancy-regex"]`.

*Source-code preservation note:* The original evidence package contains the 15 benchmark artifacts listed in Section 7 (`14` files hashed in `SHA256_MANIFEST.txt` plus the manifest itself). The Rust crate source files (`RTF_NRTF_RUST_ACCEL_001/bpe_comparison_001/` and its read-only sibling crates `rtf_v4_rs/` and `nrtf_v3_rs/`) are **not** bundled inside this evidence directory and remain preserved separately in the local Rust workspace. The exact benchmarked `BPE_2K` vocabulary snapshots are preserved here under `snapshots/`.

---

## 3. Three Evaluated Datasets

Identical prepared test splits from Phase 6 (`datasets_prepared/`), identical document ordering and UTF-8 bytes across all three tokenizers:

| Dataset | Test Docs | UTF-8 Bytes | Train Split (for fitting) |
|---|---:|---:|---|
| `gsm8k_main` | `1,319` | `729,560` | `6,726` docs (`3,644,058` bytes) |
| `cpython_stdlib` | `179` | `1,301,038` | `1,276` docs (`8,666,242` bytes) |
| `mbpp_sanitized` | `257` | `119,956` | `120` docs (`58,551` bytes) |
| **Total** | **`1,755`** | **`2,150,554`** | — |

Exact train/test file SHA-256 hashes are recorded in `implementation_and_configuration_manifest.md`.

---

## 4. Benchmark Methodology

- **Hardware / OS:** MSI Thin 15 B13UDX, 13th Gen Intel Core `i5-13420H` (8 cores / 12 logical processors), `15.71 GiB` RAM, Windows 11 (`10.0.26300`).
- **Compiler / Build:** `rustc 1.100.1 (20ddd0171 2026-11-25)`, `cargo 1.100.1 (3acc79c0c 2026-11-05)`, release profile (`opt-level = 3`, `lto = "thin"`, `codegen-units = 1`, `-C link-self-contained=yes`).
- **Timing Protocol:** `warmup = 2`, `repeats = 10` full-split passes per `(dataset, tokenizer, operation)` (`180` timed rows in `raw_repeat_timings.csv`).
- **Execution Loop:** Single-threaded sequential per-document encode/decode loop for all three tokenizers (no `encode_batch` / multi-threaded execution during timed passes).
- **Units:** Decimal `MB/s` (`utf8_bytes / 1,000,000 / elapsed_s`) exclusively. Binary `MiB/s` is never used.
- **Fit Time:** Measured separately from encode/decode throughput (`fit_seconds`).
- **Decode Strictness:** `RTF_0_4_1_RUST` was measured with **`strict=true`** decoding (and `NRTF_0_3_1_RUST` with `on_unk_strict=true`). In `rtf_v4_rs::decode_bytes`, `strict=true` allocates an intermediate `effective` vector and performs a 2-pass `[T, R, V]` grammar check per document.

---

## 5. Verification Results (Reconstruction, Determinism, Parity, Integrity)

- **Exact byte + SHA-256 reconstruction (`reconstruction_verification.csv`):** `5,265 / 5,265` (`100.0000%`) — `1,755 / 1,755` exact matches for each tokenizer, `0` mismatches.
- **Repeated-run determinism (`raw_repeat_timings.csv`):** `180 / 180` timed repeats matched the reference encoded SHA-256 (encode) and original UTF-8 bytes (decode).
- **`BPE_2K` Phase 6 parity gate (`bpe_2k_parity_check.json`):**
  - `gsm8k_main`: `V = 2,048 / 2,048`, `252,689 / 252,689` test tokens, `0 / 1,529` chunk mismatches vs Phase 6 `encoded_splits.pkl`.
  - `cpython_stdlib`: `V = 2,048 / 2,048`, `429,391 / 429,391` test tokens, `0 / 1,764` chunk mismatches vs Phase 6 `encoded_splits.pkl`.
  - `mbpp_sanitized`: `V = 1,880 / 1,880`, `49,402 / 49,402` test tokens vs `tokenizer_benchmark_results.json` (no cached pickle retained for MBPP).
- **Original manifest integrity (`SHA256_MANIFEST.txt`):** Verified **`14 / 14`** files, `0` mismatches, `0` missing, `0` extra prior to adding this `PUBLICATION_README.md`. (`SHA256_MANIFEST.txt` is preserved unmodified; this `PUBLICATION_README.md` is intentionally outside that original 14-file manifest.)

---

## 6. Principal Findings (Measured)

- **Highest measured encode and decode throughput:** `NRTF_0_3_1_RUST` across all three datasets:
  - Encode (mean ± SD, decimal `MB/s`): `34.58 ± 2.27` (GSM8K), `44.78 ± 3.28` (CPython), `34.29 ± 2.44` (MBPP).
  - Decode (mean ± SD, decimal `MB/s`): `277.67 ± 26.33` (GSM8K), `399.31 ± 35.17` (CPython), `371.07 ± 13.76` (MBPP).
  - Relative to `BPE_2K_RUST`: `9.63×–12.81×` faster encode and `11.17×–16.46×` faster decode.
- **Fewest tokens produced:** `BPE_2K_RUST` across all three datasets:
  - `252,689` (`0.3464 tok/B`, GSM8K), `429,391` (`0.3300 tok/B`, CPython), `49,402` (`0.4118 tok/B`, MBPP).
  - `1.23×–1.52×` fewer tokens than `NRTF_0_3_1_RUST` and `2.11×–2.97×` fewer than `RTF_0_4_1_RUST`.
- **Smallest vocabulary (dataset-dependent):** `BPE_2K_RUST` on GSM8K and CPython (`2,048` vs `8,192` NRTF and `12,050`/`38,515` RTF); `NRTF_0_3_1_RUST` on MBPP (`1,063` vs `1,171` RTF and `1,880` BPE_2K).
- **RTF 0.4.1 Rust throughput (`strict=true` decode):** Encode `10.12 ± 4.36` (GSM8K), `28.02 ± 6.25` (CPython), `16.41 ± 0.71` (MBPP) `MB/s`; Decode `158.54 ± 20.46` (GSM8K), `91.97 ± 7.38` (CPython), `173.85 ± 13.52` (MBPP) `MB/s`.

---

## 7. Scientific Distinctions and Limitations

Readers must preserve all of the following distinctions when citing or interpreting this package:

1. **Structural and fallback differences:** `RTF_0_4_1_RUST` emits explicit `[T, R, V]` tags (`50.02%–50.19%` `T:/R:/EOS` tokens) and 2-token fallback pairs `(R:UTF8_BYTE, V:B_xx)` (`7.46%–26.41%` pair share, double the raw `V:B_xx` share). `NRTF_0_3_1_RUST` emits a flat span stream with 1-token `<0xXX>` byte fallbacks (`8.69%–24.28%`). `BPE_2K_RUST` includes all 256 byte values in its initial `ByteLevel` alphabet and emits `0` `<unk>` / `0` fallback-tagged tokens. Fallback percentages across these three designs are **not** semantically equivalent.
2. **Decoder strictness limitation:** `RTF_0_4_1_RUST` was measured with **`strict=true`** decoding in this benchmark (extra per-document vector allocation and 2-pass `[T, R, V]` pairing validation). Decoder comparisons must retain this methodological limitation.
3. **Unprofiled BPE hypotheses:** Possible performance effects on `BPE_2K_RUST` from `fancy-regex` (versus C `onig`), `ByteLevel` remapping, or decoder allocations remain **hypotheses**, not established causes.
4. **Implementation speed ≠ language superiority:** These results compare three specific Rust implementations and configurations on one CPU host. They do **not** constitute a general claim about programming-language superiority.
5. **Exact reconstruction ≠ language-model quality:** Achieving `100%` byte-exact round-trip reconstruction verifies lossless coding only; it says nothing about downstream LM perplexity or BPB.
6. **Token count ≠ execution speed:** Fewer tokens (`BPE_2K_RUST`) did not yield faster single-document Rust execution speed here, and higher throughput (`NRTF_0_3_1_RUST`) did not yield fewer tokens.
7. **No universal superiority claim:** Different configurations optimize different axes (`BPE_2K` for compactness/utilization, `NRTF 0.3.1*` for throughput, `RTF 0.4.1` for explicit typed-role structure with byte-exact reconstruction). This benchmark does not establish universal tokenizer superiority.
8. **Vocabulary-size context:** Configured vocabularies vary widely (`1,063`–`38,515`). Larger vocabulary size does not imply intrinsic superiority.
9. **Noncanonical status & governance:** `NRTF 0.3.1*` remains a **noncanonical internal prototype** (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`). `RTF 0.2.1` remains canonical. This benchmark does not alter any canonical status or historical Phase 6/7/8/10 verdict.
10. **Cross-harness caution:** Do not rank throughput figures from this Rust harness directly against historical Python or mixed-unit (`MiB/s`) Phase 6/8 benchmarks.

---

## 8. Package Contents (16 Files Total)

### Original Frozen Artifacts (15 files; 14 entries hashed in `SHA256_MANIFEST.txt`)
- `BENCHMARK_REPORT.md`
- `benchmark_summary.csv`
- `benchmark_summary.json`
- `raw_repeat_timings.csv` (`180` rows)
- `token_efficiency_comparison.csv`
- `reconstruction_verification.csv` (`5,265` rows)
- `implementation_and_configuration_manifest.md`
- `bpe_2k_parity_check.json`
- `anatomy_metadata.json`
- `benchmark_comparison_chart.png`
- `benchmark_comparison_chart.svg`
- `snapshots/bpe_2k_gsm8k_main_tokenizer.json`
- `snapshots/bpe_2k_cpython_stdlib_tokenizer.json`
- `snapshots/bpe_2k_mbpp_sanitized_tokenizer.json`
- `SHA256_MANIFEST.txt` (`14/14` verified, unmodified)

### Added Publication Wrapper (1 file, intentionally outside original manifest)
- `PUBLICATION_README.md` (this file)
