# Diagnostic Investigation Report — `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001`

**Date:** 2026-12-22  
**Scope:** Isolated, read-only forensic investigation of the two discrepancies surfaced in frozen benchmark `RTF_NRTF_PYTHON_BPE_BENCHMARK_001`.  
**Governance:** Original Python benchmark, frozen Rust benchmark (`0e890075…`), original Python/Rust source files, and historical Phase 6/7/8/10 evidence remain **100% unmodified**. No new full-scale benchmark, no training/inference, no BPB experiments, no GitHub push, no Phase 11 work.

---

## 1. Discrepancy B1 — `RTF_0_4_1` CPython Vocabulary Mismatch (`38,496` vs. `38,515`)

### Verdict: **100% RESOLVED (Exact Root Cause Proven)**

- **Observed gap:** Python `V = 38,496`, Rust `V = 38,515` (`only_rs = 19`, `only_py = 0`).
- **Exact root cause:** **NOT** a Unicode table version difference and **NOT** a regex engine mismatch. It is a **UTF-8 byte-length vs. Unicode character-length bug** in `rtf_v4_rs/src/lib.rs`:
  - Python (`rtf_v4/tokenizer.py:364`): `if concept == "STRING_LITERAL" and len(value) > 4:` counts **Unicode code points**.
  - Rust (`rtf_v4_rs/src/lib.rs:682`): `if static_c == "STRING_LITERAL" && value.len() > 4` counts **UTF-8 bytes**. (Same byte-length check also exists at lines `672` and `923`.)
- **Source of all 19 entries:** Every single one of the 19 Rust-only entries (`V:ι`, `V:т`, `V:ᲀ`–`V:ᲈ`, `V:ṡ`, `V:ẛ`, `V:ι`, `V:ΐ`, `V:ΰ`, `V:ꙋ`, `V:ﬅ`, `V:ﬆ`) originates from short 3–4-char (`5–8` UTF-8 byte) quoted Unicode literals in **CPython training document `doc_idx=987`** (e.g., `'ᲀ'`, `'ιι'`, `'ᲄᲅ'`, `'ﬅ'`, `'ﬆ'`). See `rtf_unicode_vocabulary_analysis.csv` for all 19 code points, Unicode names, categories, counts, and examples.
- **Exact proof (`rtf_token_id_diagnostic.json`):** Changing *only* `len(val) > 4` → `len(val.encode("utf-8")) > 4` in an isolated in-memory simulation reproduced Rust's **exact `38,515`-entry `itos` list** in identical order (`simulation_exact_itos_list_match_rust = true`, `0` missing, `0` extra).
- **Token-ID shift impact:** First differing vocab index is `27,713` (`V:└` in Python vs. `V:ᲄ` in Rust), shifting **`10,783` shared symbols**. None of the 19 entries appear in the CPython test split's emitted symbols, which is why test token count (`907,422`), fallback count (`42,923`), and byte reconstruction (`179/179`) matched identically even though `ref_encoded_sha256` differed.
- **Parity status:** Remains **NON-MATCH** on the frozen benchmark until an approved versioned patch updates `rtf_v4_rs` (`proposed_patch_analysis.md`, Option A).

---

## 2. Discrepancy B2 — `BPE_2K` Literal Special-Token Failure & Invalid UTF-8 API Limitation

### Verdict: **100% RESOLVED (Exact Mechanism Proven)**

- **Special-token round-trip failure:** `Bpe2kArm.decode` (`benchmark_tokenizers.py:114`) executes `clean = [i for i in ids if i not in (PAD, UNK, BOS, EOS)]`. Because `<pad>=0`, `<unk>=1`, `<bos>=2`, and `<eos>=3` are registered `AddedToken` specials, literal occurrences in user text are encoded as `{0, 1, 2, 3}` and then **deleted** on decode (`0 / 7` literal-special cases pass).
- **Isolated recovery test (`bpe_special_token_diagnostic.json`, `diagnostic_test_results.csv`):**
  - Outer-wrapper-only stripping (`ids[1:-1]` with `skip_special_tokens=False`) recovered **`7 / 7`** literal-special cases **100% byte-exactly** without modifying the Phase 6 tokenizer or vocabulary.
  - **Residual ambiguity:** Control IDs `{0, 1, 2, 3}` remain overloaded in padded, truncated, or model-generated sequences. Unambiguous arbitrary-context round-trip requires escaping (like NRTF `<esc>:`) or role separation (like RTF `V:`), which would alter the Phase 6 `BPE_2K` recipe.
- **Invalid UTF-8 raw-byte limitation (`bpe_byte_api_limitation.md`):**
  - `BPE_2K`'s `str`-only API raises `TypeError: TextInputSequence must be str` on raw bytes `b"\x00\x01hello\xff\xfe\x80world\x00"`.
  - Both `RTF_0_4_1` and `NRTF_0_3_1*` preserve raw invalid UTF-8 bytes **100% losslessly** via `encode_bytes`/`decode_bytes`.
- **Ordinary benchmark impact:** Zero on the 1,755 Phase 6 test documents (`1,755/1,755` exact byte match for all 3 tokenizers).

---

## 3. Deliverables in `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001\`

- `DIAGNOSTIC_REPORT.md` — this report
- `rtf_unicode_vocabulary_analysis.csv` — all 19 Rust-only entries with code points, Unicode metadata, counts, and example literals
- `rtf_token_id_diagnostic.json` — simulation proof (`38,515/38,515` exact order match) & token-ID shift stats (`10,783` shifted shared symbols)
- `bpe_special_token_diagnostic.json` — registered specials, Phase 6 vs. outer-wrapper decode results, raw-byte & lone-surrogate error logs
- `bpe_byte_api_limitation.md` — ordinary-text vs. collision-safe vs. arbitrary-byte matrix
- `proposed_patch_analysis.md` — isolated experimental patch proposals (NOT applied)
- `diagnostic_test_results.csv` — unified 11-case test table across `BPE_2K` (P6 & outer-strip), `RTF 0.4.1`, and `NRTF 0.3.1*`
- `SHA256_MANIFEST.txt` — integrity manifest over all diagnostic artifacts
