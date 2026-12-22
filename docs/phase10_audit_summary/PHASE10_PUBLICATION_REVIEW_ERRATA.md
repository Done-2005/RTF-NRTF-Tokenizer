# Phase 10 Publication Review Errata & Disclosure Addendum

**Date:** 2026-12-22  
**Applies to:** Frozen `PHASE10_COMPREHENSIVE_COMPARISON` and `PHASE10_INDEPENDENT_EVIDENCE_VERIFICATION_001` publication copies.

> **Why this addendum exists:** The Phase 10 comparison reports, charts, source CSVs, and independent verification package are preserved verbatim (apart from mandatory `<workspace>` / `<user_home>` local-path redaction and LF-normalized publication manifests). An independent full-scale publication review conducted on 2026-12-22 identified the following **non-fabrication labeling, visual, and minor prose issues** that should be resolved in any camera-ready manuscript figures before external journal submission.

## 1. Summary of Findings

| # | Severity | Affected Artifacts | Finding | Impact / Camera-Ready Fix |
|---|---|---|---|---|
| 1 | **Moderate** | `benchmark_phase8.py` line 203; `Fig03`, `Fig04`, `Fig07`, `Fig10`; `PHASE10_MASTER_COMPARISON.csv` (`encode_mb_s` / `decode_mb_s`) | **Unit mislabeling & mixing (`MiB/s` vs. `MB/s`, 4.86% shift):** `benchmark_phase8.py` divides by `1024 * 1024` (binary **MiB/s**), whereas Phase 6 remediation divides by `1e6` (decimal **MB/s**). Charts and master columns label Phase 8 values as `MB/s`, and `Fig10` / master CSV mix decimal `MB/s` (P6: `M01,M02,M04,M05,M07`) and binary `MiB/s` (P8: `M08-M28`) in the same columns. *(Also recorded in `DISCREPANCY_REGISTER.csv` as `DR-001`.)* | Multiply P8 values by `1.048576` for decimal `MB/s`, or relabel P8 explicitly as `MiB/s` in separate columns. Example: `NRTF 0.3.0*` CPython `12.28 / 22.28 MiB/s` = `12.88 / 23.36 MB/s`; `RTF 0.4.0` CPython `5.23 / 12.73 MiB/s` = `5.48 / 13.35 MB/s`. |
| 2 | **Moderate** | `Fig03`, `Fig04`, `Fig07`, `Fig10`; `PHASE10_MASTER_COMPARISON.csv` | **`"idle host"` label vs. logged telemetry:** `phase8_benchmark_full.json` logs `bg_cpu_pct = 16.67%` (start) and `12.11%` (end) with no idle-CPU threshold enforced in `benchmark_phase8.py`. `PHASE6_REMEDIATION_RESULTS.json` logs `init BG CPU 14.89%`. | Replace `"idle host"` with actual logged background CPU ranges and note no threshold enforcement in Phase 8. |
| 3 | **Minor (visual)** | `Fig05_Losslessness_And_OOV_Comparison.png` (Panel D & Panels A–C) | In **Panel D**, the dataset legend overlaps and clips the green callout box (`see fallback panel E`). In **Panels A–C**, `100% (1319/1319)` extends slightly past the `100` bar edge toward the right spine. | Reposition callout/legend in Panel D; extend `xlim` slightly (e.g., to `130`) on Panels A–C. |
| 4 | **Minor (visual)** | `Fig09_Structural_Tag_Inflation.png` (Panels C & D) | Vertical dashed red arrows (`structural inflation gap`) cross directly through the black bar labels `31.91%` (Panel C) and `40.10%` (Panel D). | Offset arrows horizontally or nudge bar labels slightly left. |
| 5 | **Minor (prose typo)** | `PHASE10_INDEPENDENT_EVIDENCE_VERIFICATION_001/FINAL_VERIFICATION_REPORT.md` line 26 | Prose states CPython Stdlib test split is `1,303,038` bytes. The verified raw value in `DATASET_DENOMINATOR_CHECKS.csv`, `PHASE8_BENCHMARK_RESULTS.csv`, and Phase 10 docs is **`1,301,038` bytes** (2,000-byte typo). | Read `1,301,038` bytes; raw CSVs and calculations are unaffected. |

## 2. Additional Scope Notes for External Publication

- **Benchmark vs. patched versions:** Phase 10 charts and tables report the benchmarked `RTF 0.4.0` and `NRTF 0.3.0*` versions; isolated defect-remediation patches `RTF 0.4.1` and `NRTF 0.3.1*` are archived separately in `Done-2005/RTF-NRTF-Tokenizer` and documented in `campaigns/TBAF_FINAL_TECHNICAL_AUDIT_001/`.
- **Minor visual/caption polish:** In `Fig08` Panel C, `NRTF 0.2.0*` GSM8K and CPython points slightly overlap near `5.32M` params / `1.97–1.99` BPB; in `Fig01`, token density is deterministic on a fixed split (not an `n=5` stochastic average).
- **Publication verdict preserved:** Engineering / negative-result / methodology paper is **conditionally ready with mandatory disclosures**; tokenizer-superiority claims are **NOT supported**; canonical NRTF claims are **BLOCKED** (`NON_CANONICAL_INTERNAL_PROTOTYPE_*`, `G14 PARTIAL`).
- **Path redaction:** Per repository publication policy (`PUBLICATION_SAFETY_REDACTION_NOTE.md`), local absolute paths were replaced with `<workspace>` / `<user_home>` and text files normalized to LF (`\n`) before generating publication `MANIFEST.sha256` files. No measured numbers, verdicts, or artifact digests of underlying datasets/checkpoints were altered.
