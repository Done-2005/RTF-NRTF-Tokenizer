# Publication README — `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001`

**Package Type:** Frozen, isolated forensic diagnostic package  
**Date:** 2026-12-22  
**Repository:** `Done-2005/RTF-NRTF-Tokenizer`  
**Related Frozen Benchmarks:** `RTF_NRTF_RUST_BPE_BENCHMARK_001` (`0e890075a12c56f617df6be61b3abb2a5ea4dd5f`) and `RTF_NRTF_PYTHON_BPE_BENCHMARK_001`  
**Status:** Preserved for research traceability only. **No original implementation, benchmark result, or canonical status was modified.**

---

## 1. Purpose

This standalone directory documents the isolated, read-only root-cause investigation of the two discrepancies identified in `RTF_NRTF_PYTHON_BPE_BENCHMARK_001`. It is kept separate from both frozen benchmark packages.

---

## 2. Key Verified Findings

1. **RTF CPython vocabulary mismatch (`38,496` Python vs. `38,515` Rust — proven cause):**
   - Caused by a **UTF-8 byte-length vs. Unicode code-point-length** discrepancy in `rtf_v4_rs/src/lib.rs` lines `672`, `682`, and `923` (`.len()` in Rust counts UTF-8 bytes, while `len()` in Python counts Unicode characters) — **not** a Unicode table version or regex difference.
   - All 19 Rust-only entries (`V:ι`, `V:т`, `V:ᲀ`–`V:ᲈ`, `V:ṡ`, `V:ẛ`, `V:ι`, `V:ΐ`, `V:ΰ`, `V:ꙋ`, `V:ﬅ`, `V:ﬆ`) originate from short 3–4-character (`5–8` UTF-8 byte) quoted literals in CPython training document `doc_idx=987` (`rtf_unicode_vocabulary_analysis.csv`).
   - An isolated in-memory simulation changing only `len(val) > 4` to `len(val.encode("utf-8")) > 4` reproduced Rust's exact `38,515`-entry `itos` list (`rtf_token_id_diagnostic.json`, `0` missing, `0` extra).
   - Shared-symbol IDs shift beginning at index `27,713` (`10,783` shifted symbols), while test token count (`907,422`), fallback count (`42,923`), and byte reconstruction (`179/179`) remain identical.

2. **`BPE_2K` literal special-token decoding failure (`bpe_special_token_diagnostic.json`):**
   - Phase 6 `Bpe2kArm.decode` removes all occurrences of `{PAD=0, UNK=1, BOS=2, EOS=3}`, silently dropping literal special-token strings (`0/7` literal-special test cases pass).
   - An isolated experimental workaround stripping only the outer `[BOS]...[EOS]` wrapper (`ids[1:-1]`, `skip_special_tokens=False`) recovered `7/7` cases byte-exactly without modifying the Phase 6 vocabulary or recipe, though control IDs `{0, 1, 2, 3}` remain overloaded in padded, truncated, or generated sequences.

3. **`BPE_2K` invalid UTF-8 API limitation (`bpe_byte_api_limitation.md`):**
   - `Bpe2kArm`'s `str`-only API rejects arbitrary raw invalid UTF-8 bytes (`b"\x00\x01hello\xff\xfe\x80world\x00"`) with `TypeError: TextInputSequence must be str`.
   - Both `RTF 0.4.1` and `NRTF 0.3.1*` preserve raw invalid UTF-8 bytes losslessly via `encode_bytes`/`decode_bytes`.

---

## 3. Experimental Workarounds & Preservation Boundary

- Proposed fixes documented in `proposed_patch_analysis.md` are **experimental proposals only and are NOT part of any original tokenizer release**.
- No original Python or Rust implementation was patched.
- No benchmark was re-run or overwritten.
- `RTF 0.2.1` remains canonical; `NRTF 0.3.1*` remains a noncanonical internal prototype (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).
- These diagnostics do not claim universal superiority for any tokenizer or programming language and do not evaluate downstream language-model quality.

---

## 4. Contents (9 Files Total)

- Original frozen artifacts (`8` files; `7` entries verified in `SHA256_MANIFEST.txt`):
  `DIAGNOSTIC_REPORT.md`, `rtf_unicode_vocabulary_analysis.csv`, `rtf_token_id_diagnostic.json`, `bpe_special_token_diagnostic.json`, `bpe_byte_api_limitation.md`, `proposed_patch_analysis.md`, `diagnostic_test_results.csv`, `SHA256_MANIFEST.txt` (`7/7` OK).
- Added publication wrapper (`1` file, intentionally outside original manifest):
  `PUBLICATION_README.md` (this file).
