# Three-Repository Navigation Guide (`Done-2005`)

This ecosystem divides tokenizer source code, audited research evidence, and quantitative benchmarks/charts across three purpose-specific repositories.

---

## 1. Repository Responsibilities

| Repository | URL | Primary Purpose | What Lives Here | What Is Excluded |
|---|---|---|---|---|
| **`RTF-NRTF-Tokenizer`** | https://github.com/Done-2005/RTF-NRTF-Tokenizer | **Tokenizer Implementations & Package Tests** | Canonical `RTF 0.2.1`, engineering `RTF 0.3.0` / `0.4.0`, historical `NRTF 0.1.0*`, non-canonical clean-room prototypes `NRTF 0.2.0*` / `0.3.0*`, quickstarts, version governance | Raw corpora, `.pt` checkpoints, multi-seed GPU campaign logs |
| **`TBAF-Evidence`** | https://github.com/Done-2005/TBAF-Evidence | **Campaign Evidence, Audits, Reviews & Models** | Phase 4–8 audit reports, OpenCode independent reviews, defect & claim-evidence registers, GitHub-compatible Phase 7/8 `.pt` checkpoints (`models/`), SHA-256 manifests | Phase 6 checkpoints `>100 MiB` (`6` of `24` files exceed GitHub non-LFS limit), raw third-party datasets |
| **`TBAF-Benchmarking`** | https://github.com/Done-2005/TBAF-Benchmarking | **Benchmarks, Scripts, Raw Metrics & Charts** | `tbaf/` Phase 4 intrinsic suite, Phase 6 remediation benchmarks, Phase 7 & 8 CPU/OOV/reconstruction scripts + CSV/JSONs, `phase8_comparative_charts/` (`CompFig01`–`CompFig12`), figure scripts | Restricted external POC wheels/datasets (`tbaf/` local POC artifacts excluded from GitHub) |

---

## 2. Canonical vs. Engineering vs. Non-Canonical Map

- **Canonical Track A Baseline:** `RTF-NRTF-Tokenizer/rtf_published/relational-token-framework/` (`0.2.1`) — preserved unmodified.
- **Engineering Track A Candidates:** `RTF-NRTF-Tokenizer/rtf_engineering/rtf_v0_3_0/` (Phase 7) and `rtf_v0_4_0/` (Phase 8).
- **Non-Canonical Track B Prototypes:** `RTF-NRTF-Tokenizer/experimental/nrtf-aww-cleanroom-prototype/` (`0.1.0`), `nrtf-aww-cleanroom-v0_2_0/` (`0.2.0`), and `nrtf-aww-cleanroom-v0_3_0/` (`0.3.0`, strictly `NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0`).

---

## 3. Research Timeline & Phase Status

| Phase | Outcome / Status | Primary Location in `TBAF-Evidence` |
|---|---|---|
| **Phase 4E / 4G / 4H / 4I** | Deterministic & preregistered foundational runs | `campaigns/TBAF_PHASE4*_*/`, `campaigns/TBAF_POST_CAMPAIGN_*/` |
| **Phase 5 & 5B** | Planning & design resolution (`Phase 5B` stopped incomplete locally; **NOT** valid confirmatory evidence) | `phase5/` (`decision_resolution/`, `planning/`) |
| **Phase 6 (Original + Remediation)** | Audited 50-run campaign (`PARTIALLY_VALIDATED_REQUIRES_REMEDIATION`); methodological issues fixed & re-evaluated separately | `campaigns/TBAF_PHASE6_SCIENTIFIC_REMEDIATION_001/` |
| **Phase 7** | Independent RTF (`0.3.0`) & NRTF (`0.2.0*`) correctness fixes (`IMPROVED_BUT_PARTIALLY_VALIDATED`); raw LM JSON excluded due to `DEF-P7-01` | `campaigns/TBAF_PHASE7_RTF_NRTF_IMPROVEMENT_001/` + `models/phase7_lm_checkpoints/` |
| **Phase 8 (Final Closure)** | CPU speed, storage, byte-exact SHA-256 & bounded Stdlib LM (`PHASE8_COMPLETE_WITH_DOCUMENTED_LIMITATIONS`; no Phase 9) | `campaigns/TBAF_PHASE8_FINAL_CLOSURE_001/` + `models/phase8_cpython_stdlib/` |
| **Phase 8 Supplementary Audit** | Cross-version `0.2.1/0.3.0/0.4.0` & `0.1.0*/0.2.0*/0.3.0*` comparative audit, 12 charts & traceability (`PHASE8_EVIDENCE_COMPLETE_WITH_LIMITATIONS`) | `campaigns/TBAF_PHASE8_SUPPLEMENTARY_AUDIT_001/` (charts in `TBAF-Benchmarking/phase8_comparative_charts/`) |
| **Phase 10 Audit & Independent Verification** | Cross-phase comparison (`Fig01`–`Fig10`), publication readiness, and read-only Tests A/B/C verification (`RESEARCH_EVIDENCE_AUDIT_COMPLETE_WITH_LIMITATIONS`; `INDEPENDENT_VERIFICATION_COMPLETE_WITH_LIMITATIONS`; no Phase 9) | `campaigns/PHASE10_COMPREHENSIVE_COMPARISON/` & `campaigns/PHASE10_INDEPENDENT_EVIDENCE_VERIFICATION_001/` (charts in `TBAF-Benchmarking/phase10_comprehensive_comparison/`; summary in `docs/phase10_audit_summary/`) |
