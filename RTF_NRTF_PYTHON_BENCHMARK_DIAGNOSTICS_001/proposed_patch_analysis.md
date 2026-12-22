# Proposed Patch Analysis (Experimental — NOT Applied)

**Date:** 2026-12-22  
**Status:** **Proposals only.** Zero original Python or Rust source files were modified. Do not apply without explicit owner approval and a new versioned benchmark/regression suite.

---

## 1. Proposed Patch A — `rtf_v4_rs` UTF-8 Byte Length vs. Unicode Char Length

### Exact Root Cause (100% Proven)
In `RTF_NRTF_RUST_ACCEL_001/rtf_v4_rs/src/lib.rs`, three length checks use `.len()` (**UTF-8 byte length**) where Python `rtf_v4/tokenizer.py` uses `len()` (**Unicode code-point count**):

| File & Line (Rust) | Current Code (UTF-8 bytes) | Python Equivalent (chars) | Proposed Experimental Fix |
|---|---|---|---|
| `rtf_v4_rs/src/lib.rs:672` | `value.len() > 4` | `rtf_v4/tokenizer.py:360` (`len(value) > 4`) | `value.chars().count() > 4` |
| `rtf_v4_rs/src/lib.rs:682` | `value.len() > 4` | `rtf_v4/tokenizer.py:364` (`len(value) > 4`) | `value.chars().count() > 4` |
| `rtf_v4_rs/src/lib.rs:923` | `raw_val.len() > 3` | `rtf_v4/tokenizer.py:540` (`len(raw_val) > 3`) | `raw_val.chars().count() > 3` |

*(Fast ASCII optimization note: `if value.len() > 4 && value.chars().count() > 4` avoids scanning chars whenever byte length is already `<= 4`, while keeping exact Unicode-char semantics!)*

### Proof Without Editing Original Source
An isolated in-memory Python simulation replacing `len(val) > 4` with `len(val.encode("utf-8")) > 4` reproduced Rust's **exact** `38,515`-entry `itos` vocabulary list (`simulation_exact_itos_list_match_rust = true`, `[]` missing, `[]` extra, exact order match across all `38,515` entries!).

### Expected Effect if Applied in a Future Version (e.g., `rtf_v4_rs` patch)
- `cpython_stdlib` vocabulary drops from `38,515` → **`38,496`** (exact match with Python).
- All `10,783` shifted shared-symbol IDs realign (`first_differing_vocab_index = 27,713` eliminated).
- `cpython_stdlib / RTF_0_4_1` `ref_encoded_sha256` expected to match Python (`9 / 9` cells exact token-ID SHA-256 parity).
- Minimal runtime impact (fast-path guard `value.len() > 4` short-circuits ASCII strings in O(1)).
- *Also note:* Audit `nrtf_v3_rs` separately for any `.len()` vs `.chars().count()` sites (it already achieved `3/3` exact SHA-256 parity on all 3 datasets, including `cpython_stdlib`, so no discrepancy exists there on these corpora).

---

## 2. Proposed Patch B — `BPE_2K` Special-Token Decoding (Two Separate Options)

### Option B1: Wrapper-Only Stripping (Preserves Frozen Phase 6 Vocabulary & Recipe)
Change only the decode wrapper in **future** callers (do NOT modify historical Phase 6 scripts):

```python
# Experimental — preserves exact Phase 6 token IDs & vocab
def decode_preserve_inner(tok, ids: list[int]) -> str:
    if len(ids) >= 2 and ids[0] == BOS and ids[-1] == EOS:
        ids = ids[1:-1]
    return tok.decode(ids, skip_special_tokens=False)
```

- **Verified result:** Fixes `7 / 7` literal special-token test cases in `diagnostic_test_results.csv`.
- **Limitation:** Does **not** eliminate `{0, 1, 2, 3}` ID overloading in padded, truncated, or model-generated sequences. Safe **only** for unpadded single-document `[BOS] + body + [EOS]` round-trips.

### Option B2: Escaping / Non-Overloaded Control Tokens (Changes Tokenizer Recipe)
For unambiguous arbitrary-context round-trip (matching NRTF's `<esc>:` guarantee or RTF's `V:` separation), register literal escaping or pass `add_special_tokens=False` without matching literal strings inside `AddedToken`.
- **Status:** **Do NOT apply to `BPE_2K`**, because it changes the Phase 6 `BPE_2K` recipe and would break exact Phase 6 token-ID parity (`0 / 3,293` chunks). Reserve only for a newly named experimental baseline if required in future work.

---

## 3. Proposed Patch C — Raw Arbitrary-Byte Support for `BPE_2K`
- Not possible with HuggingFace `Bpe2kArm`'s `str`-only API without an invertible byte-to-Unicode pre-encoder (e.g., mapping `0x00..0xFF` to GPT-2's printable `ByteLevel` Unicode alphabet directly, bypassing UTF-8 decoding).
- **Status:** Out of scope for Phase 6 `BPE_2K` reproduction; keep documented explicitly as a known API boundary vs. `RTF 0.4.1` and `NRTF 0.3.1*`.
