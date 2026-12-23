# Three-Repository Navigation Guide

| Repository | Purpose | Target GitHub URL | Pre-Migration HEAD |
|---|---|---|---|
| **A: `RTF-NRTF-Tokenizer`** | Actual RTF & NRTF tokenizer implementations (Python & Rust), specs, API docs, unit tests | `https://github.com/Done-2005/RTF-NRTF-Tokenizer` | `12ea0c6258a4d05958f9d114a6ffebae9bd80b4d` |
| **B: `TBAF-Evidence-Archive`** | Complete frozen historical research, benchmark results, diagnostics, charts, manifests | `https://github.com/Done-2005/TBAF-Evidence-Archive` *(pending rename from `TBAF-Evidence`)* | `888b5f1e95b63084fb52d017dc20f6220989cbc2` |
| **C: `TBAF-Benchmarking-Tools`** | Executable benchmark harnesses, scripts, schemas, dependency manifests, tooling | `https://github.com/Done-2005/TBAF-Benchmarking-Tools` *(pending rename from `TBAF-Benchmarking`)* | `0c1a8605d055c7036e4d0c1905720f622057b45c` |

## Cross-Repository Traceability

- **Rust benchmark (`RTF_NRTF_RUST_BPE_BENCHMARK_001`)** — Frozen evidence in **B** (origin: Repo A commit `0e890075a12c56f617df6be61b3abb2a5ea4dd5f`); harness in **C** (`rust_harnesses/bpe_comparison_001/`); Rust tokenizer crates evaluated in **A** (`rust/rtf_v4_rs/`, `rust/nrtf_v3_rs/`).
- **Python benchmark (`RTF_NRTF_PYTHON_BPE_BENCHMARK_001`)** — Frozen evidence in **B** (origin: Repo A commit `12ea0c6258a4d05958f9d114a6ffebae9bd80b4d`); runner in **C** (`python_harnesses/rtf_nrtf_python_bpe_benchmark_001/run_python_benchmark.py`); Python implementations evaluated in **A** (`rtf_engineering/rtf_v0_4_1/`, `experimental/nrtf-aww-cleanroom-v0_3_1/`).
- **Discrepancy diagnostics (`RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001`)** — Frozen evidence in **B** (origin: Repo A commit `12ea0c6258a4d05958f9d114a6ffebae9bd80b4d`).
- **Historical Phases 4E–10** — Complete frozen archive in **B** (`campaigns/`, `figures/`, `models/`, `phase5/`, `tbaf_historical_benchmarks/`); framework/scripts in **C**.
- **Governance:** `RTF 0.2.1` remains canonical. `NRTF 0.3.1*` remains a non-canonical internal prototype (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).
