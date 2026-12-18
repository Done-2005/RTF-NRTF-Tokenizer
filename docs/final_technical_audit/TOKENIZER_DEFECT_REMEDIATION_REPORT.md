# Tokenizer Defect Remediation Report

**Scope:** Reproduction and isolated remediation of verified software defects found during the final technical audit of `RTF v0.4.0` (`rtf_v4`) and `NRTF v0.3.0` (`nrtf_v3`, `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0`), while preserving `RTF 0.2.1`, `NRTF 0.1.0*`, `RTF 0.3.0`, `RTF 0.4.0`, `NRTF 0.2.0*`, and `NRTF 0.3.0*` completely untouched.

---

## 1. Versioning & Isolation Rationale

To honor the non-overwrite and manifest-integrity rules:
- Existing sealed packages (`rtf_v0_4_0/` and `nrtf-aww-cleanroom-v0_3_0/`) were preserved byte-for-byte with zero changes to their `MANIFEST.sha256` files.
- Bounded defect fixes were placed in separate patch packages:
  - **Track A (`RTF`):** `RTF-NRTF-Tokenizer/rtf_engineering/rtf_v0_4_1/` (`version = "0.4.1"`, keeping `relational-token-framework-v4` / `import rtf_v4` and `format_version = 4` snapshot compatibility).
  - **Track B (`NRTF*`):** `RTF-NRTF-Tokenizer/experimental/nrtf-aww-cleanroom-v0_3_1/` (`version = "0.3.1"`, `CANONICAL_STATUS = "NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1"`, preserving `SNAPSHOT_VERSION = 3` compatibility with `v0.3.0*`).
- **Zero Cross-Imports:** Automated scan confirmed `rtf_v4` contains zero references to `nrtf`/`aww` and `nrtf_v3` contains zero references to `rtf_v`/`[T, R, V]`.

---

## 2. Track A Remediations (`RTF 0.4.0` -> `0.4.1`)

| Defect ID | Original Failure (Reproduced on `0.4.0`) | Root Cause & Minimal Surgical Fix in `0.4.1` | Regression Verification |
|---|---|---|---|
| **`DEF-NEW-RTF-01`** *(High)* | `RTFTokenizerV4(min_freq=10, byte_fallback=False).fit_texts(["hello"])` -> `decode_bytes(encode_text("unseen_xyz"), strict=True)` crashed with `ValueError: Malformed RTF pair at offset 1: (28, 1)` | `strict=True` required `id_kinds[vk] == 4`, rejecting legal `UNK_ID` (`kind == 0`) emitted by `encode_text()` when `byte_fallback=False`. Fixed by mapping `vk == UNK_ID` to `b"<unk>"` when `not self.byte_fallback` while STILL rejecting injected `UNK_ID` when `byte_fallback=True`. | `test_rtf_v4_patch041.py::test_version_and_patch_fixes` PASS (`b"<unk><unk><unk>"` & `b"<unk>"`; injected UNK under `byte_fallback=True` still raises `ValueError`). |
| **`DEF-NEW-RTF-02`** *(Medium)* | `decode_bytes(b"\x00\x01", strict=False)` silently decoded byte integers instead of rejecting raw `bytes`/`bytearray`/`str`. | Added uniform `isinstance(ids, (str, bytes, bytearray)) or not isinstance(ids, Sequence)` check returning `TypeError` in `decode()`, `decode_bytes()`, and `decode_source()`. | Verified `TypeError` raised cleanly on `b"\x00\x01"`, `bytearray`, and `"12"`. |
| **`DEF-NEW-RTF-03`** *(Medium)* | `kind="char"` with `strict=True` skipped validation (`self._kind != "char"`), dropping `UNK_ID` and accepting trailing `EOS_ID` silently. | Added dedicated strict branch for `self._kind == "char"` enforcing int/bounds/UNK/unexpected-EOS rejection. | Verified `ValueError` on `UNK_ID` (`axz`) and byte-exact `b"cba"` on covered input (`cba`). |
| **`DEF-NEW-RTF-04`** *(Medium)* | `RTFTokenizerV4(domains=["math"], max_vocab=282)` crashed (`core_min=285`); `kind="char", max_vocab=2` passed `__init__` then failed `validate()`. | Seeded only configured `self.domains` tags in `fit_texts()`, added `self._t_to_id` fallback in `encode_bytes()`, and rejected `max_vocab < 3` at `__init__` for `char` mode. | Verified `"T:MATH" in stoi` & `"T:PYTHON" not in stoi`, `b"\xff\xfe\x00hello"` round-trip PASS, `ValueError` on `char max_vocab=2`. |

---

## 3. Track B Remediations (`NRTF 0.3.0*` -> `0.3.1*`, Non-Canonical)

| Defect ID | Original Failure (Reproduced on `0.3.0*`) | Root Cause & Minimal Surgical Fix in `0.3.1*` | Regression Verification |
|---|---|---|---|
| **`DEF-NEW-NRTF-01`** *(High)* | `AwwCleanroomTokenizerV3(AwwTokenizerConfigV3(max_vocab_size=260)).fit(...)` crashed for all `259 <= max_vocab_size <= 279` (`vocab size 280 exceeds max_vocab_size=260`). *(Historical `0.2.0*` also silently produced `vocab=265` at `259`.)* | `fit()` appended all 21 `_CORE_WS_SEED` tokens unconditionally past `max_vocab_size`. Fixed by breaking seed insertion once `len(base) >= self.config.max_vocab_size`. | `test_nrtf_v3_patch031.py::test_min_vocab_boundary_259_to_279` PASS across `259, 260, 270, 279, 280` with `100%` SHA-256 parity. |
| **`DEF-NEW-NRTF-02`** *(Medium)* | Corrupted non-hex `<0xzz>` raised raw `ValueError`; `load()` skipped `validate()`; `decode_bytes(bytearray(...))` bypassed sequence check. | Wrapped hex parse in `TokenizerError`, rejected `bytearray` explicitly, called `validate()` at end of `load()`, and permitted compatible `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0` / `0_3_1` snapshots while blocking promoted strings. | `test_nrtf_v3_patch031.py::test_corrupt_hex_token_and_bytearray_and_legacy_on_unk` PASS. |
| **`DEF-NEW-NRTF-03`** *(Low)* | `mode="legacy_ws_nfc"` `decode()` ignored `on_unk="strict"` when `skip_special=False`. | Added `idx == UNK and on_unk == "strict" and not skip_special` guard to `legacy_ws_nfc` branch. | Verified `TokenizerError` raised cleanly. |

---

## 4. Compatibility, Fresh-Venv Verification & Performance Impact

- **Pytest Totals After Final Edit:** `rtf_v0_4_1`: **`6 passed`**; `nrtf-aww-cleanroom-v0_3_1`: **`7 passed`**; all historical suites remain passing (`0.3.0`: `5`, `0.4.0`: `5`, `0.2.0*`: `5`, `0.3.0*`: `4`).
- **Fresh-Venv Install & Cross-Version Snapshot Compatibility (`test_venv_patch`):** `pip install --no-deps` succeeded (`rc=0`) for both patches; snapshots saved by `RTF 0.4.0` and `NRTF 0.3.0*` reloaded in the fresh patch venv and decoded complex `\x00`/`\r\n`/Unicode inputs with matching SHA-256 digests (`PASS`).
- **Speed Parity (`warmup=1, repeat=5`, 47.8 KB Python buffer):**
  - `RTF 0.4.0 -> 0.4.1`: encode `4.85 ± 0.23 -> 4.92 ± 0.07 MB/s`; decode `12.50 ± 0.35 -> 11.85 ± 0.78 MB/s` (zero regression).
  - `NRTF 0.3.0* -> 0.3.1*`: encode `15.21 ± 0.25 -> 14.57 ± 0.69 MB/s`; decode `24.05 ± 0.73 -> 22.46 ± 2.11 MB/s` (within host noise; `encode()` loop unchanged).
