# Controlled Full-Scale Python vs. Rust Benchmark Report (`RTF_NRTF_PYTHON_BPE_BENCHMARK_001`)

**Date:** 2026-12-22  
**Frozen Rust Reference:** `RTF_NRTF_RUST_BPE_BENCHMARK_001` (`https://github.com/Done-2005/RTF-NRTF-Tokenizer/tree/main/RTF_NRTF_RUST_BPE_BENCHMARK_001`, commit `0e890075a12c56f617df6be61b3abb2a5ea4dd5f`)  
**Status:** Complete, validated, **not published to GitHub** (awaiting owner review).  
**Governance:** `RTF 0.2.1` remains canonical. `NRTF 0.3.1*` (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1`) remains a noncanonical internal prototype (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`). No Phase 9 or Phase 11 work was performed.

> **Core Scientific Guardrail:** `RTF 0.4.1` and `NRTF 0.3.1*` are genuine **pure-Python stdlib vs. pure-Rust** comparisons. **`BPE_2K` is NOT pure Python** — both arms execute HuggingFace's Rust `tokenizers` core (`0.23.3` via PyO3 with `onig` vs. `0.23.2` Rust crate with `fancy-regex`). Results are presented per dataset without universal superiority claims.

---

## 1. Visual Summary

![Controlled Python vs. Rust Benchmark](benchmark_comparison_chart.png)

---

## 2. Python Benchmark Results (Decimal `MB/s`, `warmup=2`, `repeats=10`, Default GC Enabled)

| Dataset | Tokenizer | Vocab (Util %) | Tokens (`tok/B`) | Enc Mean ± SD (MB/s) | Enc Min–Max (MB/s) | Dec Mean ± SD (MB/s) | Dec Min–Max (MB/s) | Fit (s) | Exact SHA-256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|:---:|
| `gsm8k_main` | `RTF_0_4_1_PYTHON` | `12,050` (`41.2%`) | `709,176` (`0.9721`) | `0.70 ± 0.03` | `0.65 – 0.74` | `2.01 ± 0.32` | `1.52 – 2.41` | `6.7878` | `1,319/1,319` |
| `gsm8k_main` | `NRTF_0_3_1_PYTHON` | `8,192` (`51.5%`) | `371,941` (`0.5098`) | **`4.21 ± 0.34`** | `3.50 – 4.65` | **`5.51 ± 0.33`** | `4.77 – 5.87` | `2.8255` | `1,319/1,319` |
| `gsm8k_main` | `BPE_2K_PYTHON`† | **`2,048`** (`90.3%`) | **`252,689` (`0.3464`)** | `0.80 ± 0.11` | `0.64 – 0.94` | `3.82 ± 0.39` | `3.15 – 4.30` | **`1.4544`** | `1,319/1,319` |
| `cpython_stdlib` | `RTF_0_4_1_PYTHON` | `38,496` (`23.2%`) | `907,422` (`0.6975`) | `1.66 ± 0.13` | `1.43 – 1.84` | `2.86 ± 0.20` | `2.57 – 3.12` | `11.8596` | `179/179` |
| `cpython_stdlib` | `NRTF_0_3_1_PYTHON` | `8,192` (`62.8%`) | `526,495` (`0.4047`) | **`3.75 ± 0.27`** | `3.39 – 4.08` | **`6.36 ± 0.54`** | `5.32 – 6.89` | `4.6556` | `179/179` |
| `cpython_stdlib` | `BPE_2K_PYTHON`† | **`2,048`** (`89.5%`) | **`429,391` (`0.3300`)** | `0.93 ± 0.10` | `0.78 – 1.07` | `5.24 ± 0.15` | `4.92 – 5.38` | **`2.6297`** | `179/179` |
| `mbpp_sanitized` | `RTF_0_4_1_PYTHON` | `1,171` (`50.8%`) | `146,672` (`1.2227`) | `1.11 ± 0.05` | `1.04 – 1.18` | `2.02 ± 0.11` | `1.88 – 2.24` | `0.0872` | `257/257` |
| `mbpp_sanitized` | `NRTF_0_3_1_PYTHON` | **`1,063`** (`48.4%`) | `75,097` (`0.6260`) | **`3.53 ± 0.48`** | `2.50 – 4.21` | **`5.47 ± 0.25`** | `5.05 – 5.79` | **`0.0345`** | `257/257` |
| `mbpp_sanitized` | `BPE_2K_PYTHON`† | `1,880` (`59.7%`) | **`49,402` (`0.4118`)** | `0.95 ± 0.06` | `0.85 – 1.03` | `4.01 ± 0.27` | `3.53 – 4.30` | `0.0663` | `257/257` |

† `BPE_2K_PYTHON` executes HuggingFace's Rust `tokenizers 0.23.3` core via PyO3 bindings (not pure Python).

---

## 3. Controlled Python vs. Rust Comparison (`Rust speedup = Rust MB/s ÷ Python MB/s`)

| Dataset | Family | Comparison Type | Enc Py → Rs (MB/s) | **Enc Rust Speedup** | Dec Py → Rs (MB/s) | **Dec Rust Speedup** | Fit Py → Rs (s) | **Fit Rust Speedup** |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `gsm8k_main` | `RTF_0_4_1` | Pure Py vs Pure Rs | `0.70 → 10.12` | **`14.53×`** | `2.01 → 158.54` | **`78.73×`** | `6.79 → 0.50` | `13.44×` |
| `gsm8k_main` | `NRTF_0_3_1*` | Pure Py vs Pure Rs | `4.21 → 34.58` | **`8.22×`** | `5.51 → 277.67` | **`50.38×`** | `2.83 → 0.16` | `17.91×` |
| `gsm8k_main` | `BPE_2K`† | PyO3 vs Rust crate | `0.80 → 3.59` | `4.48×` | `3.82 → 24.87` | `6.51×` | `1.45 → 0.50` | `2.88×` |
| `cpython_stdlib` | `RTF_0_4_1` | Pure Py vs Pure Rs | `1.66 → 28.02` | **`16.91×`** | `2.86 → 91.97` | **`32.18×`** | `11.86 → 1.29` | `9.21×` |
| `cpython_stdlib` | `NRTF_0_3_1*` | Pure Py vs Pure Rs | `3.75 → 44.78` | **`11.94×`** | `6.36 → 399.31` | **`62.78×`** | `4.66 → 0.44` | `10.55×` |
| `cpython_stdlib` | `BPE_2K`† | PyO3 vs Rust crate | `0.93 → 3.49` | `3.76×` | `5.24 → 29.50` | `5.64×` | `2.63 → 1.33` | `1.98×` |
| `mbpp_sanitized` | `RTF_0_4_1` | Pure Py vs Pure Rs | `1.11 → 16.41` | **`14.80×`** | `2.02 → 173.85` | **`86.26×`** | `0.087 → 0.009` | `9.62×` |
| `mbpp_sanitized` | `NRTF_0_3_1*` | Pure Py vs Pure Rs | `3.53 → 34.29` | **`9.72×`** | `5.47 → 371.07` | **`67.86×`** | `0.034 → 0.003` | `12.99×` |
| `mbpp_sanitized` | `BPE_2K`† | PyO3 vs Rust crate | `0.95 → 2.88` | `3.03×` | `4.01 → 22.54` | `5.62×` | `0.066 → 0.053` | `1.25×` |

**Notable cross-language ranking reversal (mixed result preserved explicitly):**
- In **Rust**, `RTF_0_4_1_RUST` beat `BPE_2K_RUST` on both encode (`2.82×–8.02×`) and decode (`3.12×–7.71×`) across all 3 datasets.
- In **Python**, because `BPE_2K_PYTHON` delegates heavy work to Rust via PyO3 while `RTF_0_4_1_PYTHON` runs pure Python, **`BPE_2K_PYTHON` beat `RTF_0_4_1_PYTHON` on decode across all 3 datasets** (`3.82 vs 2.01`, `5.24 vs 2.86`, `4.01 vs 2.02` MB/s) **and on `gsm8k_main` encode** (`0.80 vs 0.70` MB/s).
- `NRTF_0_3_1*` achieved the highest measured encode and decode throughput in **both** Python (`3.53–4.21` enc, `5.47–6.36` dec MB/s) and Rust (`34.29–44.78` enc, `277.67–399.31` dec MB/s).

**Separate Diagnostic — `RTF_0_4_1_PYTHON` `strict=False` Decode (`diagnostic_rtf_strict_false.csv`, NOT mixed into primary):**
- `gsm8k_main`: `2.92 ± 0.19 MB/s` (`1.45×` faster than `strict=True` `2.01 MB/s`)
- `cpython_stdlib`: `3.76 ± 0.24 MB/s` (`1.31×` faster than `strict=True` `2.86 MB/s`)
- `mbpp_sanitized`: `2.64 ± 0.19 MB/s` (`1.31×` faster than `strict=True` `2.02 MB/s`)

---

## 4. Token Efficiency (Separate from Execution Speed)

- **Identical token counts between Python and Rust:** **`9 / 9` cells (`0` token-count difference everywhere).**
- **Fewest tokens:** `BPE_2K` on all 3 datasets (`252,689` / `0.3464 tok/B` GSM8K; `429,391` / `0.3300 tok/B` CPython; `49,402` / `0.4118 tok/B` MBPP).
- **NRTF density preserved:** `0.5098` (GSM8K), `0.4047` (CPython), `0.6260` (MBPP) `tok/B` (`1.23×–1.52×` more tokens than `BPE_2K`).
- **RTF structural overhead preserved:** `0.9721` (GSM8K), `0.6975` (CPython), `1.2227` (MBPP) `tok/B` (`~50.0%–50.2%` `T:/R:/EOS` tokens + `23.5%–37.6%` whitespace pairs + `7.5%–26.4%` fallback pairs).
- **Vocabulary utilization:** identical % across Python and Rust (`BPE_2K` `59.7%–90.3%`, `NRTF` `48.4%–62.8%`, `RTF` `23.2%–50.8%`).

---

## 5. Independent Correctness, Parity & Edge-Case Gates

| Gate | Result | Status |
|---|---|:---:|
| Exact byte + SHA-256 reconstruction (`reconstruction_verification.csv`) | **`5,265 / 5,265`** (`100.0000%`, `0` mismatches) | **PASS** |
| Repeated-run determinism (`raw_repeat_timings.csv`) | **`180 / 180`** (`0` failures) | **PASS** |
| `BPE_2K_PYTHON` vs Phase 6 `encoded_splits.pkl` | `0/1,529` GSM8K, `0/1,764` CPython chunk mismatches; exact `V=1,880`, `49,402` tok MBPP | **PASS** |
| Token-ID SHA-256 parity vs Rust (`token_id_parity_verification.csv`) | **`8 / 9` EXACT MATCH**; **`1 / 9` NON-MATCH (`cpython_stdlib / RTF_0_4_1`)** | **PARTIAL (Documented)** |
| Edge cases: empty string, whitespace, multibyte Unicode, unseen ASCII | All `3 / 3` exact byte round-trip on all 3 datasets | **PASS** |
| Edge case: literal special tokens (`"<pad> <unk> <bos> <eos> ..."`) | `RTF`: **PASS**; `NRTF`: **PASS**; **`BPE_2K`: FAIL (`exact_bytes=false`)** | **FAIL (BPE_2K only)** |
| Edge case: raw invalid UTF-8 bytes (`b"\x00\x01hello\xff\xfe\x80world\x00"`) | `RTF`: **PASS**; `NRTF`: **PASS**; `BPE_2K`: `str`-only API (unsupported) | **PASS (RTF/NRTF) / N/A (BPE)** |

### Exact Root Cause of the `1 / 9` Token-ID Non-Match (`cpython_stdlib / RTF_0_4_1`)
- `RTF_0_4_1_RUST` has `V = 38,515` vs `RTF_0_4_1_PYTHON` `V = 38,496` (**`only_rs = 19`, `only_py = 0`**).
- The exact 19 extra entries in Rust are rare non-ASCII Unicode letters/ligatures from CPython stdlib's training files:
  `['V:ι', 'V:т', 'V:ᲀ', 'V:ᲁ', 'V:ᲂ', 'V:ᲃ', 'V:ᲄ', 'V:ᲅ', 'V:ᲆ', 'V:ᲇ', 'V:ᲈ', 'V:ṡ', 'V:ẛ', 'V:ι', 'V:ΐ', 'V:ΰ', 'V:ꙋ', 'V:ﬅ', 'V:ﬆ']`
- None appear as differences in test token count (`907,422 == 907,422`), fallback count (`42,923 == 42,923`), or byte reconstruction (`179/179 == 179/179`), but inserting them into the sorted vocabulary shifts downstream token IDs, causing `ref_encoded_sha256` to differ (`15f898e1…` vs `2207d405…`). (Plausibly a Unicode table version difference between Rust `1.100.1` and Python `3.12.10` in regex/character classification.)

### Edge-Case Finding on `BPE_2K` Literal Special Tokens
- Because `Bpe2kArm` registers `<pad>, <unk>, <bos>, <eos>` as HuggingFace `AddedToken` specials and strips IDs `{0, 1, 2, 3}` on decode, literal special-token strings in text are silently dropped (`exact_bytes=false`). Both `RTF_0_4_1` and `NRTF_0_3_1*` preserve them losslessly.

---

## 6. Fairness & Confounder Analysis

| Category | Factor | Evidence / Classification |
|---|---|---|
| **A. Algorithmic** | `RTF` `[T,R,V]` + 2× fallback vs `NRTF` flat span + 1× `<0xXX>` vs `BPE_2K` ByteLevel merges | **Measured:** accounts for token counts & fallback shares, not pure language speed |
| **B. Implementation** | `BPE_2K` PyO3 (`0.23.3`, `onig`) vs Rust crate (`0.23.2`, `fancy-regex`) | **Confounder (measured gap `3.0×–6.5×`):** combines PyO3 call/conversion overhead + regex backend difference; NOT pure Python vs. Rust |
| **B. Implementation** | `RTF_0_4_1` `cpython_stdlib` `+19` Unicode vocab entries | **Measured:** causes `1/9` token-ID SHA-256 non-match; `0` test token-count diff |
| **B. Implementation** | `RTF_0_4_1` `strict=true` decode matched on both sides | **Measured diagnostic:** `strict=false` is `1.31×–1.45×` faster in Python (unmixed in `diagnostic_rtf_strict_false.csv`) |
| **C. Runtime / Language** | Pure Python interpreter loop, per-token object/tuple allocation, Python `re` NFA vs Rust `regex` DFA/NFA, GC collections | **Measured:** `RTF` pure-Py→Rs `14.5×–16.9×` enc / `32.2×–86.3×` dec; `NRTF` `8.2×–11.9×` enc / `50.4×–67.9×` dec; `cpython_stdlib/RTF_0_4_1_PYTHON` triggered **`[110, 10, 0]`** GC collections during 10 encode repeats (vs `[0, 0, 0]` for NRTF!) |
| **D. Hardware / Env** | Same host (`i5-13420H`), OS, datasets, ordering, `warmup=2`, `repeats=10` | **Controlled:** decimal `MB/s` formula verified identically on all 180+180 rows |

*(Individual attribution inside `BPE_2K` between PyO3 FFI overhead, string conversion, and `onig` vs. `fancy-regex` remains a **hypothesis** until profiled separately.)*

---

## 7. Evidence Package Inventory (`RTF_NRTF_PYTHON_BPE_BENCHMARK_001\`)

- `BENCHMARK_REPORT.md` — this report
- `IMPLEMENTATION_EQUIVALENCE_REPORT.md` — pre-benchmark equivalence & dependency report
- `environment_manifest.md` — hardware, Python `3.12.10`, `tokenizers 0.23.3`, dataset hashes, GC deltas
- `benchmark_summary.csv` & `benchmark_summary.json`
- `raw_repeat_timings.csv` (`180` rows, `0` determinism failures)
- `token_efficiency_comparison.csv`
- `python_vs_rust_comparison.csv` (per-dataset encode, decode, and fit speedup ratios)
- `reconstruction_verification.csv` (`5,265` rows, `0` mismatches)
- `token_id_parity_verification.csv` (`8/9` exact SHA-256, `1/9` documented `+19` CPython RTF diff)
- `diagnostic_rtf_strict_false.csv` (separate unmixed diagnostic)
- `anatomy_metadata.json`, `edge_case_verification.json`, `runtime_metadata.json`
- `run_python_benchmark.py` (reproducibility script)
- `benchmark_comparison_chart.png` & `.svg`
- `SHA256_MANIFEST.txt`
