# RTF-NRTF-Tokenizer — Repository A (Tokenizer Implementations)

**Role:** The actual RTF and NRTF tokenizer implementations (Python and Rust).  
**Three-Repository Architecture:**
- **Repository A (this repo):** `Done-2005/RTF-NRTF-Tokenizer` — actual tokenizer implementations, specs, API docs, build configs, and tokenizer unit tests.
- **Repository B:** `Done-2005/TBAF-Evidence-Archive` *(pending GitHub rename from `Done-2005/TBAF-Evidence`)* — complete frozen historical research, benchmark evidence, diagnostics, charts, and manifests.
- **Repository C:** `Done-2005/TBAF-Benchmarking-Tools` *(pending GitHub rename from `Done-2005/TBAF-Benchmarking`)* — executable benchmarking harnesses, scripts, dependency lockfiles, and validation tooling.

---

## What Belongs Here
- `rtf_published/relational-token-framework/` — **Canonical** `RTF 0.2.1` published Python package and unit tests.
- `rtf_engineering/rtf_v0_3_0/`, `rtf_v0_4_0/`, `rtf_v0_4_1/` — Engineering Python RTF patch lines and unit tests.
- `experimental/nrtf-aww-cleanroom-prototype/` (`v0.1.0`), `nrtf-aww-cleanroom-v0_2_0/`, `nrtf-aww-cleanroom-v0_3_0/`, `nrtf-aww-cleanroom-v0_3_1/` — **Non-canonical** internal NRTF prototype Python packages (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).
- `rust/rtf_v4_rs/` (`0.4.1`) & `rust/nrtf_v3_rs/` (`0.3.1*`, non-canonical) — Independent Rust tokenizer crates copied from local workspace `RTF_NRTF_RUST_ACCEL_001/`.
- `PHASE7_PHASE8_VERSION_GOVERNANCE.md`, `INSTALL_AND_QUICKSTART.md`, `MIGRATION_PROVENANCE_REGISTER.csv`, `REPOSITORY_NAVIGATION.md`.

## What Explicitly Does NOT Belong Here
- Historical benchmark outputs, CSVs, JSON results, diagnostic reports, or charts → **Repository B (`TBAF-Evidence-Archive`)**.
- General benchmarking harnesses, Rust CLI runners, `BPE_2K` comparison crates, or chart scripts → **Repository C (`TBAF-Benchmarking-Tools`)**.

> **Migration Status (Copy-First Stage Complete):** Historical benchmark/diagnostic packages (`RTF_NRTF_RUST_BPE_BENCHMARK_001/`, `RTF_NRTF_PYTHON_BPE_BENCHMARK_001/`, `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001/`), audit docs (`docs/`), and the 167 embedded prototype evidence files have been **copied and SHA-256 verified** in Repository B. Original copies remain here temporarily pending approved Stage G source cleanup.

## Governance
- `RTF 0.2.1` remains the canonical published version.
- `NRTF 0.3.1*` remains a non-canonical internal prototype (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).
- No tokenizer promotion, Phase 9 authorization, or Phase 11 work is performed by this reorganization.
