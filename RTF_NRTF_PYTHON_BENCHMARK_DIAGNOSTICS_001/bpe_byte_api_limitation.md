# BPE Byte-API Limitation Analysis — `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001`

**Date:** 2026-12-22  
**Scope:** Read-only diagnostic analysis of the Phase 6 `BPE_2K` string-only interface and special-token stripping behavior. No changes were made to `BPE_2K`, its vocabulary, or any benchmark result.

---

## 1. Two Distinct Limitations Identified

### Limitation 1: Literal Special-Token Stripping (`Bpe2kArm.decode`)
In `TBAF_PHASE6_CONFIRMATORY_VALIDATION_001/scripts/benchmark_tokenizers.py` (lines 108–115):

```python
def encode(self, text: str) -> list[int]:
    return [BOS] + self.tok.encode(text).ids + [EOS]

def decode(self, ids: list[int]) -> str:
    clean = [i for i in ids if i not in (PAD, UNK, BOS, EOS)]
    return self.tok.decode(clean, skip_special_tokens=False)
```

Because `<pad>=0`, `<unk>=1`, `<bos>=2`, and `<eos>=3` are registered as HuggingFace `AddedToken` special tokens, `self.tok.encode("<pad> <unk> <bos> <eos>")` emits the literal control IDs `0, 1, 2, 3` inside the document body. The subsequent list comprehension deletes **every** occurrence of `{0, 1, 2, 3}` before decoding — silently destroying literal user text matching any special token name.

**Empirical verification (`diagnostic_test_results.csv`):**
- Under Phase 6 `Bpe2kArm.decode`: **0 / 7** literal-special-token test cases round-trip exactly (`literal_single_pad`, `literal_single_unk`, `literal_single_bos`, `literal_single_eos`, `literal_all_specials`, `repeated_specials`, `mixed_ordinary_and_special`).
- Under **outer-wrapper-only stripping** (`ids[1:-1]`, keeping `skip_special_tokens=False`): **7 / 7** round-trip **100% byte-exactly** without modifying the Phase 6 tokenizer or vocabulary!
- **Crucial caveat:** Even with outer-wrapper stripping, **token IDs `{0, 1, 2, 3}` remain overloaded** between literal user text and control tokens (`BOS`, `EOS`, `PAD`, `UNK`). In padded batches, truncated sequences, or autoregressive generation (where `<eos>` signals stop-of-sequence and `<pad>` fills trailing slots), the decoder **cannot** reliably distinguish literal `"<eos>"` text from a control boundary without an escaping mechanism (like NRTF's `<esc>:`) or role-prefix separation (like RTF's `V:`).

### Limitation 2: `str`-Only Input API (No Arbitrary Invalid UTF-8 Bytes)
- HuggingFace `tokenizers` `Bpe2kArm.encode(text)` accepts **Python `str` (valid Unicode text) only**.
- Passing raw bytes (`b"\x00\x01hello\xff\xfe\x80world\x00"`) raises:
  `TypeError: TextInputSequence must be str`
- Passing a Python `str` containing a lone UTF-16 surrogate (`"hello\ud800world"`) is invalid UTF-8; see `bpe_special_token_diagnostic.json` (`lone_surrogate_errors`) for the exact exception recorded across all three tokenizers.
- By contrast, both `RTF_0_4_1` (`encode_bytes`/`decode_bytes`) and `NRTF_0_3_1*` (`encode_bytes`/`decode_bytes`) support arbitrary raw bytes including NUL (`\x00`) and invalid UTF-8 byte sequences with `100%` exact byte round-trip.

---

## 2. Ordinary Text Reconstruction vs. Arbitrary-Byte Reconstruction

| Capability | Phase 6 `BPE_2K` | `BPE_2K` + Outer-Strip Decode (Exp.) | `RTF 0.4.1` | `NRTF 0.3.1*` |
|---|:---:|:---:|:---:|:---:|
| Ordinary valid UTF-8 text (incl. multibyte Unicode) | PASS | PASS | PASS | PASS |
| Empty string | PASS | PASS | PASS | PASS |
| Literal `<pad>/<unk>/<bos>/<eos>` inside clean `[BOS]+body+[EOS]` doc | **FAIL** | PASS (overloaded IDs) | PASS | PASS |
| Unambiguous literal `<pad>/<unk>/<bos>/<eos>` in padded/generated stream | **FAIL** | **FAIL (ambiguous IDs)** | PASS (`V:` role) | PASS (`<esc>:` prefix) |
| Raw invalid UTF-8 bytes (`\x00`, `\xff`, `\xfe`, `\x80`) | Unsupported (`str`-only) | Unsupported (`str`-only) | **PASS** | **PASS** |
| All 1,755 Phase 6 benchmark test documents | `1,755/1,755` | `1,755/1,755` | `1,755/1,755` | `1,755/1,755` |

*Conclusion:* Do **not** conflate ordinary-text round-trip (`1,755/1,755` on GSM8K/CPython/MBPP) with arbitrary-byte or collision-safe special-token round-trip. Byte-preserving recovery of literal special tokens **without** ID ambiguity requires an escaping or role-separation scheme (which changes the tokenizer recipe/vocabulary and therefore must NOT be applied to the frozen Phase 6 `BPE_2K` baseline).
