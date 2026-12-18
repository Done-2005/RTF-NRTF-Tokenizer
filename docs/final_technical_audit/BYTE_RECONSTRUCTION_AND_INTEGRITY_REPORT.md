# Byte Reconstruction & Cryptographic Integrity Verification Report

**Summary:** Bit-exact `original_bytes == reconstructed_bytes` (with SHA-256 parity) is preserved across **100.0%** of tested lossless inputs on `RTF 0.3.0`, `0.4.0`, `0.4.1` and non-canonical `NRTF 0.2.0*`, `0.3.0*`, `0.3.1*`, whereas legacy canonical `RTF 0.2.1` (`0%`) and legacy `NRTF 0.1.0*` (`0%`) remain lossy historical baselines.

---

## 1. Corpus-Wide SHA-256 Parity (`1,755` Validation Documents)

Verified directly from `PHASE8_RECONSTRUCTION_RESULTS.csv`:
- **Datasets:** `gsm8k_main` (`1,319` docs), `cpython_stdlib` (`179` docs), `mbpp_sanitized` (`257` docs).
- **Results:**
  - `RTF 0.2.1` / `NRTF 0.1.0*`: **`0.0%`** exact byte match (whitespace/formatting collapsed; `<unk>` emitted on unseen words).
  - `RTF 0.3.0` / `RTF 0.4.0` / `NRTF 0.2.0*` / `NRTF 0.3.0*`: **`1,755 / 1,755` (`100.0%`)** exact byte & SHA-256 parity on UTF-8 text.

---

## 2. Adversarial Edge-Case & Malformed Stream Matrix (`audit_fuzz_tokenizers.py` + `pytest`)

Verified `13 / 13` adversarial inputs directly (`original_bytes == reconstructed_bytes` + matching SHA-256) on **`RTF 0.3.0`, `RTF 0.4.0`, `RTF 0.4.1`, `NRTF 0.2.0*`, `NRTF 0.3.0*`, and `NRTF 0.3.1*`**:
1. Empty string `""` / empty bytes `b""`
2. Long unseeded space runs (`" " * 17`)
3. Leading & trailing mixed spaces/tabs/newlines (`"   hello   \n\t  "`)
4. Control whitespace (`\r\n`, `\r`, `\f`, `\v`)
5. Embedded NUL bytes (`"abc\x00def\x00\n"`)
6. Multilingual Unicode & emoji (`"café ☕ 日本語 മലയാളം العربية π≈3.14159 🚀\n"`)
7. NFD combining marks vs NFC (`"cafe\u0301 vs caf\u00e9\n"` — zero normalization destruction)
8. Collision literals (`"WS_20 WS_0a B_41 B_00 <0x41> <0x00> <unk> <pad> <eos> <esc>:hi"`)
9. Compound code operators (`**=`, `//=`, `>>=`, `:=`, `!=`, `->`, `::`, `<-`)
10. Unseen CamelCase/snake_case compound identifiers (including `split_subwords="always"` & `"fallback"`)
11. Multi-line string literals with embedded tabs/CRLF (`'x = "abc\r\n\t\x00def"\n'`)
12. Unclosed quotes with UTF-8 suffixes
13. Sustained `50+ KB` multi-block Python buffer

### Raw Binary, Surrogate & Malformed Input Guards

| Probe Category | `RTF 0.3.0` | `RTF 0.4.0` | **`RTF 0.4.1` (Patched)** | `NRTF 0.2.0*` | `NRTF 0.3.0*` | **`NRTF 0.3.1*` (Patched)** |
|---|---|---|---|---|---|---|
| Raw binary `b"\xff\xfe\x00"` via `encode_bytes` | FAIL (`Missing API`) | **PASS** | **PASS** | FAIL (`Missing API`) | **PASS** | **PASS** |
| Lone surrogate `"ab\ud800cd"` on `str` encode | Rejects (`UnicodeEncodeError`) | Rejects (`ValueError`) | Rejects (`ValueError`) | Rejects (`UnicodeEncodeError`) | Rejects (`TokenizerError`) | Rejects (`TokenizerError`) |
| Tampered snapshot JSON (`load()`) | Rejects | Rejects (`ValueError`) | Rejects (`ValueError`) | Rejects | Rejects (`TokenizerError`) | Rejects (`TokenizerError`) |
| Malformed odd/swapped `[T,R,V]` under `strict=True` | Skips check | Rejects (`ValueError`) | Rejects (`ValueError`) | N/A | Rejects invalid ID | Rejects invalid ID |
| `byte_fallback=False` OOV under `strict=True` | N/A | **FAIL (`Crashes ValueError`)** | **PASS (`b"<unk>..."`)** | Returns `<unk>` | Returns `<unk>` | Returns `<unk>` |
| `decode_bytes(b"abc")` container guard | Accepts/fails loosely | **FAIL (`strict=False` leaks bytes)** | **PASS (`TypeError`)** | Rejects `bytes` | Rejects `bytes` (`bytearray` gap) | **PASS (`TokenizerError`)** |
| `char` mode `strict=True` + `UNK_ID` | N/A | **FAIL (drops UNK silently)** | **PASS (`ValueError`)** | N/A | N/A | N/A |
| Global UTF-8 replace masking when UNK present | N/A | N/A | N/A | **FAIL (`'<unk>'`)** | Rejects (`UnicodeDecodeError`) | Rejects (`UnicodeDecodeError`) |
| `max_vocab_size = 259..279` exact mode `fit()` | N/A | Enforces `core_min` | Enforces `core_min` | **FAIL (`vocab=265>259`)** | **FAIL (`Crashes 280>260`)** | **PASS (`100%` SHA-256)** |
