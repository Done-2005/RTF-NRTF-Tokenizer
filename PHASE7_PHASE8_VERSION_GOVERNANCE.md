# Phase 7, Phase 8 & Patch Release Governance — Canonical vs Non-Canonical Notice

- **Canonical baseline (`RTF 0.2.1`):** Original canonical `rtf_published/relational-token-framework/` (`pyproject.toml` version `0.2.1`; frozen internal `README.md` retains its original `0.2.0` heading untouched for provenance) is preserved untouched and remains the **sole formally approved canonical baseline**.
- **Engineering Python RTF lines (not promoted to canonical):**
  - `rtf_engineering/rtf_v0_3_0/` (Phase 7) and `rtf_engineering/rtf_v0_4_0/` (Phase 8 validated engineering version) keep strict `[T, R, V]` structure and byte-exact reversibility.
  - `rtf_engineering/rtf_v0_4_1/` is a bounded engineering patch (not promoted to canonical; see Phase 10 independent verification `FINAL_DECISION.md` §3).
- **Engineering Rust RTF crate (not promoted to canonical):**
  - `rust/rtf_v4_rs/` (`0.4.1`) is an independent Rust port copied from local `RTF_NRTF_RUST_ACCEL_001/`.
- **Non-canonical NRTF prototypes (Python & Rust):**
  - Original `experimental/nrtf-aww-cleanroom-prototype/` (`v0.1.0`) is preserved untouched.
  - `experimental/nrtf-aww-cleanroom-v0_2_0/`, `experimental/nrtf-aww-cleanroom-v0_3_0/`, `experimental/nrtf-aww-cleanroom-v0_3_1/`, and `rust/nrtf_v3_rs/` (`0.3.1*`) are STRICTLY `NON_CANONICAL_INTERNAL_PROTOTYPE_*` research prototypes; canonical NRTF/AWW identity, rights, and acceptance gates remain unresolved (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).
- **Governance status:** No promotion, Phase 9 authorization, or Phase 11 work is performed by documentation updates.
