# Regression Test Report (All Versions & Clean-Venv Verification)

**Execution Date:** 2026-12-18 (Python `3.12.10`, `pytest 9.2.0`, Windows 11)

---

## 1. Automated Package `pytest` Results

| Package Directory | Version / Status | Command | Measured Outcome |
|---|---|---|---|
| `rtf_engineering/rtf_v0_3_0/` | `0.3.0` (Phase 7) | `pytest -v` | **`5 passed in 0.16s`** (`rc=0`) |
| `rtf_engineering/rtf_v0_4_0/` | `0.4.0` (Phase 8) | `pytest -v` | **`5 passed in 0.11s`** (`rc=0`) |
| **`rtf_engineering/rtf_v0_4_1/`** | **`0.4.1` (Audit Patch)** | `pytest -v` | **`6 passed in 0.14s`** (`rc=0`; includes all 5 Phase 8 tests + `test_rtf_v4_patch041.py`) |
| `experimental/nrtf-aww-cleanroom-v0_2_0/` | `0.2.0*` (Phase 7) | `pytest -v` | **`5 passed in 0.12s`** (`rc=0`) |
| `experimental/nrtf-aww-cleanroom-v0_3_0/` | `0.3.0*` (Phase 8) | `pytest -v` | **`4 passed in 0.13s`** (`rc=0`) |
| **`experimental/nrtf-aww-cleanroom-v0_3_1/`** | **`0.3.1*` (Audit Patch)** | `pytest -v` | **`7 passed in 0.13s`** (`rc=0`; includes original 4 tests [updated version assert `0_3_1`] + `test_nrtf_v3_patch031.py`) |

*(Legacy `TBAF-Benchmarking/tbaf/tests` Phase 4 harness was also run cleanly on a fresh clone earlier: `93 passed, 18 failed, 2 skipped, 24 errors in 16.15s` due solely to excluded local external `RTF_NRTF_OPTIMIZER_POC` wheels & locked binary reference fixtures.)*

---

## 2. Adversarial Probe Suite & Fresh-Environment Install Verification

- **Adversarial Edge-Case Script (`audit_fuzz_tokenizers.py`):** `13 / 13` adversarial SHA-256 byte round-trip checks PASS across `RTF 0.3.0/0.4.0/0.4.1` & `NRTF 0.2.0*/0.3.0*/0.3.1*`; reproduced historical `RTF-SER-01`, `NRTF-LEGACY-01`, `DEF-RTF-03/04`, `DEF-NRTF-03`, and newly identified `DEF-NEW-RTF-01..04` / `DEF-NEW-NRTF-01..03` before patching.
- **Fresh Clean Venv (`test_venv_patch`):**
  - `pip install --no-deps ./rtf_engineering/rtf_v0_4_1`: **`rc=0`**
  - `pip install --no-deps ./experimental/nrtf-aww-cleanroom-v0_3_1`: **`rc=0`**
  - **Cross-Version Snapshot Compatibility (`verify_compat_fast.py`):** Snapshots saved by `RTF v0.4.0` and `NRTF v0.3.0*` reloaded inside the fresh patch venv under `v0.4.1` / `v0.3.1*` and decoded `\x00`/`\r\n`/Unicode streams with **`100%` SHA-256 parity (`PASS`)**.
- **Zero Cross-Imports Verified:** Automated scan confirms `0` cross-imports or shared code between Track A (`rtf_v4`) and Track B (`nrtf_v3`).
