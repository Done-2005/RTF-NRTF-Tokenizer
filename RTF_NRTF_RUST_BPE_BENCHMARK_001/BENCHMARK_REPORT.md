# RTF–NRTF–BPE Small Rust Benchmark Report (`BPE Comparison 001`)

**Date:** 2026-12-22  
**Workspace:** `RTF_NRTF_RUST_ACCEL_001\bpe_comparison_001\` (zero modifications to existing Rust/Python tokenizers or historical evidence)  
**Outputs:** `RTF_NRTF_RUST_BPE_BENCHMARK_001\`  
**Governance:** `RTF 0.2.1` remains canonical. `NRTF 0.3.1*` (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1`) remains a non-canonical internal prototype (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`). `BPE_2K_RUST` reproduces Phase 6 `BPE_2K` via HuggingFace `tokenizers = "=0.23.2"`. Phase 9 remains unauthorized.

> **Units & Protocol Notice:** Every throughput figure in this report is **decimal `MB/s` (`bytes / 1,000,000 / seconds`)**, measured on the same machine (`i5-13420H`, Windows 11 `10.0.26300`), same release binary (`rustc 1.100.1`, `opt-level=3`, `lto="thin"`, `codegen-units=1`), identical document order & bytes (`1,755` docs / `2,150,554` bytes), `warmup=2`, `repeats=10`, single-threaded per-document loop. Historical Phase 6/8 throughput numbers from different harnesses are **not** ranked against these results.

---

## 1. Pre-Benchmark Verification Gates (ALL PASSED)

### 1.1 Exact Phase 6 `BPE_2K` Parity Gate (`bpe_2k_parity_check.json`)

| Dataset | Vocab (Actual / Phase 6) | Test Tokens (Actual / Phase 6) | Phase 6 Chunk Mismatches | Byte-Exact Decode | Gate |
|---|---:|---:|---:|---:|:---:|
| `gsm8k_main` | `2,048 / 2,048` | `252,689 / 252,689` | **`0 / 1,529`** | `1,319 / 1,319` | **PASS** |
| `cpython_stdlib` | `2,048 / 2,048` | `429,391 / 429,391` | **`0 / 1,764`** | `179 / 179` | **PASS** |
| `mbpp_sanitized` | `1,880 / 1,880` | `49,402 / 49,402` | `N/A` (no cached pkl retained) | `257 / 257` | **PASS** |

*Transparency note:* `phase6_prereg_locked.json` records Python `tokenizers 0.23.3`. On crates.io, `0.23.2` is the corresponding Rust crate release; it was compiled with pure-Rust `fancy-regex` (`default-features = false, features = ["fancy-regex"]`) rather than C `onig`, and matched **100.00% of every retained Phase 6 token ID** (`0 / 3,293` chunk mismatches).

### 1.2 Lossless Reconstruction & Determinism (`reconstruction_verification.csv`, `raw_repeat_timings.csv`)

- **Exact byte + SHA-256 reconstruction:** **`5,265 / 5,265` (`100.0000%`)** — `1,755 / 1,755` for each tokenizer, `0` mismatches.
- **Repeated-run determinism:** **`180 / 180`** timed repeats matched the reference encoded SHA-256 (encode) and original UTF-8 bytes (decode) identically.

---

## 2. Comparison A — Actual Configured Systems

![RTF 0.4.1 vs NRTF 0.3.1* vs BPE_2K Unified Rust Benchmark](benchmark_comparison_chart.png)

### 2.1 Throughput & Timing (Decimal `MB/s`, `warmup=2`, `repeats=10`)

| Dataset | Tokenizer | Enc Mean ± SD (MB/s) | Enc Min–Max (MB/s) | Enc Mean Time (s) | Dec Mean ± SD (MB/s) | Dec Min–Max (MB/s) | Dec Mean Time (s) | Fit Time (s, separate) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `gsm8k_main` | `RTF_0_4_1_RUST` | `10.12 ± 4.36` | `5.64 – 15.46` | `0.0859` | `158.54 ± 20.46` | `106.35 – 176.16` | `0.0047` | `0.5049` |
| `gsm8k_main` | `NRTF_0_3_1_RUST` | **`34.58 ± 2.27`** | `31.10 – 37.28` | `0.0212` | **`277.67 ± 26.33`** | `217.18 – 303.07` | `0.0027` | **`0.1578`** |
| `gsm8k_main` | `BPE_2K_RUST` | `3.59 ± 0.48` | `2.24 – 3.87` | `0.2081` | `24.87 ± 5.48` | `10.71 – 28.67` | `0.0319` | `0.5042` |
| `cpython_stdlib` | `RTF_0_4_1_RUST` | `28.02 ± 6.25` | `14.57 – 33.91` | `0.0495` | `91.97 ± 7.38` | `74.13 – 98.60` | `0.0142` | `1.2873` |
| `cpython_stdlib` | `NRTF_0_3_1_RUST` | **`44.78 ± 3.28`** | `37.54 – 49.40` | `0.0292` | **`399.31 ± 35.17`** | `313.78 – 426.53` | `0.0033` | **`0.4412`** |
| `cpython_stdlib` | `BPE_2K_RUST` | `3.49 ± 0.52` | `2.43 – 3.87` | `0.3820` | `29.50 ± 1.30` | `26.82 – 30.34` | `0.0442` | `1.3307` |
| `mbpp_sanitized` | `RTF_0_4_1_RUST` | `16.41 ± 0.71` | `15.23 – 17.26` | `0.0073` | `173.85 ± 13.52` | `148.52 – 189.50` | `0.0007` | `0.0091` |
| `mbpp_sanitized` | `NRTF_0_3_1_RUST` | **`34.29 ± 2.44`** | `31.12 – 37.96` | `0.0035` | **`371.07 ± 13.76`** | `350.85 – 388.71` | `0.0003` | **`0.0027`** |
| `mbpp_sanitized` | `BPE_2K_RUST` | `2.88 ± 0.11` | `2.66 – 3.03` | `0.0418` | `22.54 ± 1.20` | `20.41 – 24.47` | `0.0053` | `0.0531` |

*Decode strictness note:* Both `RTF_0_4_1_RUST` (`strict=true`) and `NRTF_0_3_1_RUST` (`on_unk_strict=true`) ran with strict validation enabled. In `rtf_v4_rs::decode_bytes`, `strict=true` performs an extra per-document `effective` vector allocation and 2-pass `[T,R,V]` pairing check, which accounts for CPython decode running at `91.97 MB/s` here vs `241.76 MB/s` in the earlier standalone `strict=false` run (`RTF_NRTF_RUST_ACCEL_001/results/`). Those runs are **not** mixed.

### 2.2 Relative Speed Ratios (Mean Decimal MB/s)

| Dataset | NRTF Enc / BPE | RTF Enc / BPE | NRTF Enc / RTF | NRTF Dec / BPE | RTF Dec / BPE | NRTF Dec / RTF |
|---|---:|---:|---:|---:|---:|---:|
| `gsm8k_main` | `9.63×` | `2.82×` | `3.42×` | `11.17×` | `6.38×` | `1.75×` |
| `cpython_stdlib` | `12.81×` | `8.02×` | `1.60×` | `13.54×` | `3.12×` | `4.34×` |
| `mbpp_sanitized` | `11.92×` | `5.71×` | `2.09×` | `16.46×` | `7.71×` | `2.13×` |

### 2.3 Token Efficiency, Structure, and Fallback Semantics

| Dataset | Tokenizer | Total Tokens | Tokens / Byte | Bytes / Token | Vocab Size | Used IDs (Util %) | OOV `<unk>` | Fallback Count (`%`) | Effective Pair Fallback (`%`) | Structural / Special (`%`) | Whitespace Tokens (`%`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `gsm8k_main` | `RTF_0_4_1_RUST` | `709,176` | `0.9721` | `1.029` | `12,050` | `4,962` (`41.18%`) | `0` | `26,451` (`3.73%`) | `52,902` (`7.46%`) | `355,907` (`50.19%`) | `266,532` (`37.58%`) |
| `gsm8k_main` | `NRTF_0_3_1_RUST` | `371,941` | `0.5098` | `1.961` | `8,192` | `4,218` (`51.49%`) | `0` | `32,310` (`8.69%`) | `32,310` (`8.69%`) | `1,319` (`0.35%`) | `133,273` (`35.83%`) |
| `gsm8k_main` | `BPE_2K_RUST` | **`252,689`** | **`0.3464`** | **`2.887`** | **`2,048`** | `1,850` (**`90.33%`**) | `0` | `N/A (0)` | `N/A (0)` | `2,638` (`1.04%`) | merged in BPE |
| `cpython_stdlib` | `RTF_0_4_1_RUST` | `907,422` | `0.6975` | `1.434` | `38,515` | `8,931` (`23.19%`) | `0` | `42,923` (`4.73%`) | `85,846` (`9.46%`) | `453,890` (`50.02%`) | `280,318` (`30.89%`) |
| `cpython_stdlib` | `NRTF_0_3_1_RUST` | `526,495` | `0.4047` | `2.471` | `8,192` | `5,146` (`62.82%`) | `0` | `89,986` (`17.09%`) | `89,986` (`17.09%`) | `179` (`0.03%`) | `152,783` (`29.02%`) |
| `cpython_stdlib` | `BPE_2K_RUST` | **`429,391`** | **`0.3300`** | **`3.030`** | **`2,048`** | `1,833` (**`89.50%`**) | `0` | `N/A (0)` | `N/A (0)` | `358` (`0.08%`) | merged in BPE |
| `mbpp_sanitized` | `RTF_0_4_1_RUST` | `146,672` | `1.2227` | `0.818` | `1,171` | `595` (`50.81%`) | `0` | `19,370` (`13.21%`) | `38,740` (`26.41%`) | `73,593` (`50.18%`) | `34,476` (`23.51%`) |
| `mbpp_sanitized` | `NRTF_0_3_1_RUST` | `75,097` | `0.6260` | `1.597` | **`1,063`** | `515` (`48.45%`) | `0` | `18,234` (`24.28%`) | `18,234` (`24.28%`) | `257` (`0.34%`) | `18,213` (`24.25%`) |
| `mbpp_sanitized` | `BPE_2K_RUST` | **`49,402`** | **`0.4118`** | **`2.428`** | `1,880` | `1,123` (**`59.73%`**) | `0` | `N/A (0)` | `N/A (0)` | `514` (`1.04%`) | merged in BPE |

**Critical semantic distinction on fallback:** These fallback columns are **not** directly equivalent:
- **`RTF_0_4_1_RUST`:** Emits a 2-token pair `(R:UTF8_BYTE, V:B_xx)` per unseen byte. The raw `V:B_xx` share (`3.73%–13.21%`) is half the true token-stream cost (`7.46%–26.41%`).
- **`NRTF_0_3_1_RUST`:** Emits a single `<0xXX>` token per unseen byte (`8.69%–24.28%`).
- **`BPE_2K_RUST`:** Has no fallback-tagging path; all 256 raw bytes belong to the initial `ByteLevel` alphabet. Unseen words decompose into native subword/single-byte merges with `0` `<unk>` and `0` fallback tags.

**Structural overhead directly measured (`anatomy_metadata.json`):**
- In `RTF_0_4_1_RUST`, `T: + R: + EOS` tokens consume **`50.02%–50.19%`** of every token stream (`~50%` structural tax by design of the explicit `[T, R, V]` grammar).
- `WHITESPACE` pairs alone consume `37.58%` (GSM8K), `30.89%` (CPython), and `23.51%` (MBPP) of `RTF_0_4_1_RUST`'s stream — and `35.83%`, `29.02%`, and `24.25%` of `NRTF_0_3_1_RUST`'s stream (where whitespace is preserved verbatim as separate spans rather than merged into leading-space word tokens like `ByteLevel` BPE's `Ġthe`).

---

## 3. Comparison B — Vocabulary-Size Context

The three tokenizers have **very different configured vocabulary capacities** across datasets:

| Dataset | `RTF_0_4_1_RUST` Vocab | `NRTF_0_3_1_RUST` Vocab | `BPE_2K_RUST` Vocab | Ratio (RTF / BPE) | Ratio (NRTF / BPE) |
|---|---:|---:|---:|---:|---:|
| `gsm8k_main` | `12,050` | `8,192` | `2,048` | `5.88×` | `4.00×` |
| `cpython_stdlib` | `38,515` | `8,192` | `2,048` | `18.81×` | `4.00×` |
| `mbpp_sanitized` | `1,171` | `1,063` | `1,880` | `0.62×` | `0.57×` |

Key context:
1. **GSM8K and CPython:** `BPE_2K_RUST` achieves **1.23×–1.47× fewer tokens than NRTF** and **2.11×–2.81× fewer tokens than RTF** despite having a **4×–18.8× smaller vocabulary**, and uses `89.5%–90.3%` of its vocabulary on held-out test splits vs `23.2%–41.2%` (RTF) and `51.5%–62.8%` (NRTF).
2. **MBPP sanitized:** Because the training split has only `120` documents (`58,551` bytes), `RTF` and `NRTF` learn smaller vocabularies (`1,171` and `1,063`) than `BPE_2K`'s `min_frequency=2` byte-pair expansion (`1,880`). Thus MBPP's `tok/B` gap cannot be separated cleanly from vocabulary-size difference alone, though the directional pattern (`BPE < NRTF < RTF` in `tok/B`) matches GSM8K and CPython where BPE is *much smaller*.
3. **Do not equate larger vocabulary with superiority:** `RTF` and `NRTF` carry large unutilized tails on CPython/GSM8K (and still fall back byte-by-byte on unseen identifiers/words), while `BPE_2K` keeps almost all entries active. Conversely, `BPE_2K`'s speed cannot be attributed to vocabulary size alone either — see Section 4.

---

## 4. Answers to the Eight Final Analysis Questions

*(Measured findings are explicitly separated from hypotheses.)*

1. **Which tokenizer encodes fastest?**  
   - **Measured:** **`NRTF_0_3_1_RUST`** on all 3 datasets: `34.58 MB/s` (GSM8K), `44.78 MB/s` (CPython), `34.29 MB/s` (MBPP) — `1.60×–3.42×` faster than `RTF_0_4_1_RUST` and **`9.63×–12.81×`** faster than `BPE_2K_RUST`.

2. **Which tokenizer decodes fastest?**  
   - **Measured:** **`NRTF_0_3_1_RUST`** on all 3 datasets: `277.67 MB/s` (GSM8K), `399.31 MB/s` (CPython), `371.07 MB/s` (MBPP) — `1.75×–4.34×` faster than `RTF_0_4_1_RUST` (`strict=true`) and **`11.17×–16.46×`** faster than `BPE_2K_RUST`.

3. **Which tokenizer uses the fewest tokens?**  
   - **Measured:** **`BPE_2K_RUST`** on all 3 datasets: `252,689` (`0.3464 tok/B`, GSM8K), `429,391` (`0.3300 tok/B`, CPython), `49,402` (`0.4118 tok/B`, MBPP) — `1.23×–1.52×` fewer tokens than `NRTF_0_3_1_RUST` and `2.11×–2.97×` fewer than `RTF_0_4_1_RUST`.

4. **Which tokenizer has the smallest vocabulary?**  
   - **Measured:** **Dataset-dependent.**
     - On `gsm8k_main` and `cpython_stdlib`: **`BPE_2K_RUST`** (`2,048` vs `8,192` NRTF and `12,050`/`38,515` RTF).
     - On `mbpp_sanitized` (small `120`-doc train split): **`NRTF_0_3_1_RUST`** (`1,063`), followed by `RTF_0_4_1_RUST` (`1,171`), with `BPE_2K_RUST` largest (`1,880`).

5. **Does the ranking change between GSM8K, CPython, and MBPP?**  
   - **Measured:**
     - **Encode speed:** Unchanged (`NRTF > RTF > BPE_2K` on all 3).
     - **Decode speed:** Unchanged (`NRTF > RTF > BPE_2K` on all 3).
     - **Token efficiency (fewest tokens):** Unchanged (`BPE_2K < NRTF < RTF` on all 3).
     - **Fit time (fastest):** Unchanged (`NRTF < RTF ≈ BPE_2K` on GSM8K/CPython; `NRTF < RTF < BPE_2K` on MBPP).
     - **Vocabulary size (smallest):** **Yes** — changes from `BPE_2K` (GSM8K, CPython) to `NRTF` (MBPP).
     - **Vocabulary utilization (highest %):** Unchanged (`BPE_2K` highest on all 3: `90.3%`, `89.5%`, `59.7%`). On GSM8K/CPython `NRTF > RTF`, while on MBPP `RTF (50.81%) > NRTF (48.45%)`.

6. **Does RTF or NRTF offer a meaningful advantage in any measured category?**  
   - **Measured:** Yes — **throughput and fit time**, plus RTF's explicit structural representation:
     - `NRTF_0_3_1_RUST` leads encode throughput (`9.63×–12.81×` vs `BPE_2K_RUST`), decode throughput (`11.17×–16.46×` vs `BPE_2K_RUST`), and fit time (`3.0×–20.0×` faster than `BPE_2K_RUST`).
     - `RTF_0_4_1_RUST` also substantially outperforms `BPE_2K_RUST` in encode (`2.82×–8.02×`) and decode (`3.12×–7.71×`) throughput while emitting explicit `[T, R, V]` structural role tags with `100%` byte-exact reconstruction.
   - **Caveat (measured):** Neither outperforms `BPE_2K_RUST` in token count, tokens/byte, or vocabulary utilization on any dataset. No downstream LM/BPB quality was measured in this benchmark.

7. **What are the trade-offs against `BPE_2K`?**  
   - **Measured trade-off:**
     - `BPE_2K_RUST` optimizes **token compactness** (`0.330–0.412 tok/B`), **vocabulary compactness** (on larger corpora), and **vocabulary utilization** (`59.7%–90.3%`), with `0` fallback tags — at the cost of much slower single-document Rust encode/decode (`2.88–3.59 MB/s` enc, `22.54–29.50 MB/s` dec).
     - `NRTF_0_3_1_RUST` trades `+23%` to `+52%` more tokens than `BPE_2K` (and `4×` larger vocab on GSM8K/CPython, plus `8.69%–24.28%` `<0xXX>` byte fallbacks) for roughly **10×–16× higher single-document throughput** and faster fitting.
     - `RTF_0_4_1_RUST` trades **`+111%` to `+197%` more tokens** than `BPE_2K` (dominated by `~50%` `T:/R:` structural tokens, `23.5%–37.6%` whitespace pairs, and `7.5%–26.4%` fallback pairs) and larger vocab on GSM8K/CPython (`5.9×–18.8×`) for explicit `[T, R, V]` typed-role provenance plus `2.8×–8.0×` higher single-document throughput than `BPE_2K_RUST`.

8. **Measured findings vs. hypotheses on *why* these differences occur:**
   - **Measured findings:**
     - `RTF`'s `~50.0%–50.2%` `T:/R:/EOS` token share directly doubles sequence length relative to a flat value stream.
     - Both `RTF` and `NRTF` emit separate whitespace tokens (`23.5%–37.6%` of stream) instead of folding leading spaces into words.
     - Unseen identifiers/words trigger byte-by-byte fallback (`30,370`/`32,310` on GSM8K and `88,464`/`89,986` on CPython for NRTF; `23,952`/`26,451` `VARIABLE_BINDING` on GSM8K and `23,458` `SUBWORD_CONT` + `18,116` `VARIABLE_BINDING` on CPython for RTF), driving token expansion on unseen text.
     - `RTF_0_4_1_RUST`'s `strict=true` decode performs an extra allocation and 2-pass grammar check absent from `NRTF_0_3_1_RUST` and `BPE_2K_RUST`.
   - **Hypotheses (NOT directly profiled in this benchmark; require targeted follow-up profiling to confirm):**
     - `BPE_2K_RUST`'s lower encode throughput (`2.88–3.59 MB/s`) is plausibly dominated by `fancy-regex` backtracking/scanning + `ByteLevel` Unicode remapping + iterative BPE merge priority-queue work, rather than vocabulary size.
     - Compiling `tokenizers 0.23.2` with C `onig` instead of pure-Rust `fancy-regex` could change `BPE_2K_RUST`'s absolute speed (though it would not change token counts or exact parity).
     - `BPE_2K_RUST`'s lower decode throughput (`22.54–29.50 MB/s`) is plausibly caused by `ByteLevelDecoder` char-to-byte reverse-table mapping, UTF-8 validation, and intermediate string/vector allocations compared to NRTF's direct byte-slice copy table.
     - `NRTF_0_3_1_RUST`'s faster encode speed relative to `RTF_0_4_1_RUST` is plausibly explained by emitting ~half as many tokens (`371k` vs `709k` on GSM8K) and skipping RTF's syntactic role classification and `[T, R, V]` emission.

---

## 5. Evidence Files (`RTF_NRTF_RUST_BPE_BENCHMARK_001\`)

1. `BENCHMARK_REPORT.md` — this report
2. `benchmark_summary.csv` — full aggregate timing (mean/SD/min/max/median in seconds & decimal MB/s), token counts, vocab, fallback, reconstruction, determinism (`benchmark_summary.json` companion)
3. `raw_repeat_timings.csv` — all `180` per-repeat raw timing records + determinism flag
4. `token_efficiency_comparison.csv` — token density, utilization, structural/special, whitespace, and fallback semantics
5. `reconstruction_verification.csv` — all `5,265` per-document byte counts and SHA-256 hashes (`0` mismatches)
6. `implementation_and_configuration_manifest.md` — compiler, hardware, crate versions, exact commands, parity proof, dataset SHA-256 hashes
7. `bpe_2k_parity_check.json` — Phase 6 `BPE_2K` exact token-ID parity gate record
8. `anatomy_metadata.json` — RTF `[T,R,V]` & fallback-by-role counts, NRTF span & fallback-by-class counts
9. `benchmark_comparison_chart.png` & `.svg` — 4-panel verified chart
10. `snapshots/bpe_2k_*_tokenizer.json` — exact benchmarked `BPE_2K` tokenizer snapshots
11. `SHA256_MANIFEST.txt` — integrity manifest over all files in this directory
