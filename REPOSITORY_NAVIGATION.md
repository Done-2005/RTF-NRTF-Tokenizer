# Three-Repository Navigation Guide

| Repository | Primary Purpose | Live GitHub URL *(Future Name Status)* | Verified Base HEAD (before Option 1 doc polish) |
|---|---|---|---|
| **A: `RTF-NRTF-Tokenizer`** | Download and use the approved tokenizer (`RTF 0.2.1`); engineering & experimental implementations, specs, API docs, unit tests | https://github.com/Done-2005/RTF-NRTF-Tokenizer | `3ac8b213c170e3e5c92d7411bfc7636ada9b9438` |
| **B: `TBAF-Evidence`** | Inspect the research evidence — frozen historical research, benchmark results, diagnostics, charts, manifests, checkpoints | https://github.com/Done-2005/TBAF-Evidence *(planned future name: `TBAF-Evidence-Archive`; rename deferred)* | `8cb875a18b4b2be325b410cd87239dcf97e5395f` |
| **C: `TBAF-Benchmarking`** | Develop and run the benchmarking tools — harnesses, scripts, schemas, dependency manifests, locked configs | https://github.com/Done-2005/TBAF-Benchmarking *(planned future name: `TBAF-Benchmarking-Tools`; rename deferred)* | `4fe41c8ecfbb13104f733215a960519795d399a1` |

## Cross-Repository Traceability

- **Canonical tokenizer (`RTF 0.2.1`)** — **A** (`rtf_published/relational-token-framework/`).
- **Rust benchmark (`RTF_NRTF_RUST_BPE_BENCHMARK_001`)** — Frozen evidence in **B** (origin: Repo A commit `0e890075a12c56f617df6be61b3abb2a5ea4dd5f`); harness in **C** (`rust_harnesses/bpe_comparison_001/`); Rust tokenizer crates evaluated in **A** (`rust/rtf_v4_rs/`, `rust/nrtf_v3_rs/`).
- **Python benchmark (`RTF_NRTF_PYTHON_BPE_BENCHMARK_001`)** — Frozen evidence in **B** (origin: Repo A commit `12ea0c6258a4d05958f9d114a6ffebae9bd80b4d`); runner in **C** (`python_harnesses/rtf_nrtf_python_bpe_benchmark_001/run_python_benchmark.py`); Python implementations evaluated in **A** (`rtf_engineering/rtf_v0_4_1/`, `experimental/nrtf-aww-cleanroom-v0_3_1/`).
- **Discrepancy diagnostics (`RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001`)** — Frozen evidence in **B** (origin: Repo A commit `12ea0c6258a4d05958f9d114a6ffebae9bd80b4d`).
- **TBAF Phases 4E–8 & Phase 10** — Complete frozen evidence in **B** (`campaigns/`, `figures/`, `models/`, `phase5/`, `phase6_confirmatory_results/`, `phase7_reports_local/`, `phase8_reports_local/`, `experiment_run_transcripts/`, `tbaf_historical_benchmarks/`); framework, locked Phase 6 configs/manifests, and historical scripts in **C** (`tbaf/`, `historical_scripts/`).
- **NRTF Goose Compiler Track (Phase 9 & Phase 10 — separate track)** — Frozen archive in **B** (`goose_track_archive/phase9/`, `goose_track_archive/phase10/`, incl. ordinary-file archive of `d_entry_remediation_001`); recovered scripts in **C** (`historical_scripts/goose_track/`). **Do not conflate with TBAF Phase 9 (unauthorized) or TBAF Phase 10.**
- **Cross-repo Rust build guide** — **C** (`rust_harnesses/CROSS_REPO_BUILD.md`), referencing **A** at exact commit `3ac8b213c170e3e5c92d7411bfc7636ada9b9438`.
- **Governance:** `RTF 0.2.1` remains canonical. `NRTF 0.1.0*–0.3.1*` remain non-canonical internal prototypes (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`). TBAF Phase 9 was unauthorized and not executed. Phase 11 does not exist.
