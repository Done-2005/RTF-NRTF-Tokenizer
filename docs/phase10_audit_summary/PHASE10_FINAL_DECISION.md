# Phase 10 - Final Decision

**Audit:** Phase 10 Comprehensive RTF/NRTF Research Audit  
**Central question:** How do RTF and NRTF compare with BYTE and BPE in lossless tokenization, token density, language-model performance, encoding/decoding throughput, computational efficiency and reproducibility, based on the existing Phase 6, Phase 7 and Phase 8 evidence?  
**Date:** 2026-12-22 (initial draft 2026-12-20; corrections and reviewer re-reviews 2026-12-21 to 2026-12-22; final governance record and manifest 2026-12-22)  
**Authorization boundary:** Evidence inspection, offline analysis, chart/table/report generation and validation only. No training, no new LM/throughput benchmark, no inference experiment, no package install, no tokenizer/dataset/result/historical-file modification, no Git commit/push, no publishing, no Phase 9 authorization.

---

## 1. Verdict

# `RESEARCH_EVIDENCE_AUDIT_COMPLETE_WITH_LIMITATIONS`

**Meaning:** The audit is complete: all existing P6/P7/P8 evidence has been reviewed, all 10 new charts and both comparison tables have been independently validated with zero failures, and the conclusions are bounded and explicit. The limitations are scientific/design/governance limitations in the underlying evidence, not failures of this audit.

**Not chosen:**

- `RESEARCH_EVIDENCE_AUDIT_COMPLETE` — rejected because material design limitations (unmatched budgets/exposure, missing MBPP and P8 GSM8K LM, non-canonical NRTF, no joint P8 BPE/BYTE) prevent unrestricted comparative claims.
- `RESEARCH_EVIDENCE_AUDIT_REQUIRES_REMEDIATION` — rejected because no material numerical, provenance, chart or table integrity defect was found that invalidates the audit deliverables; the known defects (`DEF-P7-01`, lossy/lossless mixing risks) are annotated and handled without editing history.

---

## 2. The sixteen required questions

### Q1. What did Phase 6 prove?

**Answer:** Phase 6, after scientific remediation, proved that:

1. BPE_2K (lossless) is a strong density and BPB baseline: 0.3464 / 0.3300 / 0.4118 tokens/byte and 1.9024 / 1.9255 BPB on GSM8K / CPython.
2. BYTE_260 is lossless and content-accurate but token-inefficient (≈1 token/byte; BPB 2.9213 / 2.8794).
3. RTF_FLAT (0.2.1) and NRTF_CLEANROOM (0.1.0) are **lossy** (0% raw-byte round-trip; OOV 0.83–5.26% and 5.95–27.90%) and cannot have a lossless BPB.
4. Roughly 50% of RTF_FLAT's scored positions are structural tags, inflating its overall top-1 accuracy; on `value_known_acc` (a tokenization-dependent descriptive content-position accuracy; GSM8K targets 201,226/411,528 vs BYTE_260 727,372/728,686, BPE_2K 249,841/251,156; CPython 155,244/336,608 vs BYTE_260 1,296,026/1,296,203), RTF_FLAT is 31.91% GSM8K / 40.10% CPython, below BYTE (40.16% / 45.91%). This metric is not a fairness anchor or ranking basis.
5. Matching total parameters only (E3: BPE_2K_CAP_7M 7,107,840 vs RTF_FLAT 7,092,736, 600 steps, +15,104) produces a near tie on GSM8K value-known accuracy (31.87% vs 31.91%, +0.0435 pp RTF, n=3 vs n=5, no paired test, denominators 249,841/251,156 vs 201,226/411,528). **Architecture is NOT matched** (E3 widened backbone: shared core 6,452,480 vs RTF_FLAT 3,225,088; embedding/untied head 655,360 vs 3,867,648) and exposure differs (2.463 vs 1.702 epochs). RTF still has no BPB.
6. Equalising epochs/token exposure (~2.0 epochs, E2) narrows the BPE-vs-BYTE BPB gap from 1.0189 to 0.4307, showing exposure was a major confound; optimizer steps/warmup/schedules still differed (BYTE 1,104/110; BPE 484/48; RTF_FLAT 701/70; NRTF_CLEANROOM 421/42). Stored BPB throughout is over 256-token non-overlapping chunks with the first token of each chunk unscored while all raw test bytes remain in the denominator (0.396%-0.607% of test tokens excluded across the 14 BPB-measured rows; up to 0.981% including the lossy no-BPB arms; not complete raw-stream likelihood; no rescoring).
7. Remedy: P6 remediation is `SCIENTIFICALLY_VALIDATED_REMEDIATION_WITH_BOUNDED_CLAIMS`.

### Q2. What did Phase 7 prove?

**Answer:** Phase 7 proved that RTF and NRTF can be made **byte-exact and zero-OOV** on all three full test splits:

- RTF 0.3.0 exact, NRTF 0.2.0* exact: 100% raw round-trip, 0% OOV.
- NRTF 0.2.0* capped vocabulary at 8,192, eliminating its OOV catastrophe (up to 27.90%) and large vocabulary.
- First lossless BPB for either architecture: RTF 0.3.0 2.0914 GSM8K / 2.7592 CPython; NRTF 0.2.0* 1.9679 / 1.9898. BPB is over scored tokens against raw test bytes (256-token non-overlapping chunks; chunks <2 dropped; first token of each chunk never scored; all raw test bytes in denominator; 0.396%-0.607% tokens excluded across the 14 BPB-measured rows, up to 0.981% including lossy no-BPB arms; no rescoring) — not a complete raw-stream likelihood.
- P7 RTF LM tokenizer-fit mismatch: LM runs used `split_subwords=False` (vocab 11,996 GSM8K / 29,629 CPython; scored 708,120 / 1,547,892) while P7 intrinsic and P8 benchmark `RTF_0_3_0_exact_ws` use `split_subwords=True` (12,002 / 21,706; benchmark-encoded 711,514 / 1,466,002). Disclosed; not rescored.
- The fix had a large cost: tokens/byte increased (RTF 0.2598 -> 1.1268 CPython; NRTF 0.1092 -> 0.5108) and pure-Python decode slowed by roughly 5x–11x.
- Neither exact version beat the P6 BPE_2K reference BPB in either measured dataset.
- Phase 7 verdict: `IMPROVED_BUT_PARTIALLY_VALIDATED`.
- Historical `DEF-P7-01` mislabelled NRTF runs as RTF canonical in raw JSON; preserved untouched and annotated in Phase 10.

### Q3. What did Phase 8 prove?

**Answer:** Phase 8 proved engineering closure with documented limitations:

1. RTF 0.4.0 and NRTF 0.3.0* achieved 100% byte-exact reconstruction with SHA-256 on 1,755/1,755 documents (1,319 GSM8K + 179 CPython + 257 MBPP), 0% OOV, and passed 13/13 adversarial cases in the separate technical audit.
2. Recovery of P7 speed regressions in the controlled P8 harness (repeat=5):
   - RTF 0.4.0 decode 8.87 / 12.73 / 7.54 MB/s (2.08x / 3.05x / 1.95x over 0.3.0); encode 2.60 / 5.23 / 2.84 MB/s.
   - NRTF 0.3.0* decode 16.41 / 22.28 / 14.61 MB/s (2.63x / 3.97x / 3.46x over 0.2.0*); encode 8.67 / 12.28 / 9.22 MB/s.
3. RTF 0.4.0 reduced CPython tokens/byte 1.1268 -> 0.6975 and fallback 31.54% -> 4.73%; NRTF 0.3.0* 0.5108 -> 0.4047 and fallback 29.98% -> 17.09%.
4. Bounded CPython-only, 600-step, n=3 LM check: RTF 0.4.0 BPB 2.0193 (value-known 42.27%, targets 450,079/903,790 scored tokens); NRTF 0.3.0* BPB 1.8010 (value-known 41.13%, targets 524,163/524,342). Value-known accuracy is a tokenization-dependent descriptive content-position metric, not a fairness anchor; BPB is over scored tokens against raw test bytes (CPython raw bytes 1,301,038; RTF scored 903,790 of 907,422 benchmark-encoded tokens, excluded 3,632 = 0.4003%; NRTF scored 524,342 of 526,495, excluded 2,153 = 0.4090%; no rescoring).
5. No P8 GSM8K or MBPP LM was run; no P8 BYTE/BPE was run.
6. NRTF 0.3.0* is the fastest exact arm in the P8 controlled lossless harness and records the lowest observed CPython BPB, but remains non-canonical (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0`), with canonical rights `NOT_VALIDATED` and gate G14 `PARTIAL`; its 1.8010 BPB is unmatched (1.42x P6 BPE_2K parameters, fewer epochs 1.381 vs 1.619, P6 BPE reference carried forward, scored-token protocol).
7. Phase 8 verdict: `PHASE8_COMPLETE_WITH_DOCUMENTED_LIMITATIONS`; independent review `PASS_WITH_BOUNDED_LIMITATIONS`; no Phase 9 authorized.

### Q4. RTF vs BPE on token efficiency

**Answer: BPE wins decisively on every dataset.**

- RTF 0.4.0 / BPE tokens per byte: GSM8K 0.9721 / 0.346358 = **2.81x**; CPython 0.6975 / 0.330037 = **2.11x**; MBPP 1.2227 / 0.411834 = **2.97x**.
- RTF 0.3.0 was worse (1.1268 CPython, 3.41x BPE); RTF 0.4.0 improved CPython substantially but remains ~2.1x–3.0x BPE.
- RTF's typed `[T,R,V]` structural stream and byte fallback are the main cost.
- Lossy RTF 0.2.1's low 0.2598 token/byte is not a valid comparison (lossy, 3.69% OOV CPython).
- No RTF version beats BPE on any measured lossless token-density cell.

### Q5. NRTF vs BPE on token efficiency

**Answer: BPE wins on every dataset, but NRTF is the closest competitor.**

- NRTF 0.3.0* / BPE: GSM8K 0.5098 / 0.346358 = **1.47x**; CPython 0.4047 / 0.330037 = **1.23x**; MBPP 0.6260 / 0.411834 = **1.52x**.
- NRTF 0.2.0* was 1.47x–1.71x BPE; NRTF 0.3.0* improved CPython from 0.5108 to 0.4047.
- Residual gap is explained by the 8,192-vocabulary cap and fallback rates of 8.69% / 17.09% / 24.28%.
- Lossy NRTF 0.1.0's 0.1092 token/byte on CPython is not a valid comparison (lossy, 16.64% OOV, 142,042 vocab).
- No NRTF version beats BPE on lossless token density in any measured cell.

### Q6. Best encode throughput

**Answer:** It depends on the panel; no cross-harness winner is defensible.

- **P8 controlled lossless panel (repeat=5, whole test split):** **NRTF 0.3.0*** is fastest on all three datasets: 8.67 MB/s GSM8K, 12.28 MB/s CPython, 9.22 MB/s MBPP. RTF 0.4.0: 2.60 / 5.23 / 2.84 MB/s.
- **P6 lossless reference panel (N=500 doc batch CPython, repeat=10, different harness/corpus slice):** **BYTE_260** is fastest at 46.50 MB/s CPython (52.26 MB/s GSM8K); BPE_2K single-loop 3.24 MB/s, Rust batch 10.01 MB/s CPython.
- These panels must not be ranked against each other. Within P8, NRTF 0.3.0* is fastest exact arm on encode; within P6, BYTE is fastest.

### Q7. Best decode throughput

**Answer:** Same panel separation.

- **P8 controlled lossless panel (raw_byte_decode, SHA-256 verified):** **NRTF 0.3.0*** fastest on all three datasets: 16.41 / 22.28 / 14.61 MB/s. RTF 0.4.0: 8.87 / 12.73 / 7.54 MB/s.
- **P6 lossless reference panel (CPython):** **BYTE_260** 21.68 MB/s; BPE single-loop 15.54 MB/s; BPE Rust batch 18.07 MB/s.
- Legacy lossy decode (RTF 0.2.1 54.71 MB/s CPython; NRTF 0.1.0* 41.57 MB/s) is faster but lossy (`legacy_string_or_sym_decode`), 0% exact, and excluded from lossless ranking.
- No cross-harness speed crown.

### Q8. Lowest BPB

**Answer:** No single arm is lowest on both measured datasets, and the scope of "lowest" depends on whether all measured rows or only the headline comparison is counted.

- **GSM8K, headline cells:** **BPE_2K 1.9024** (P6 reference, n=5) is lowest among the 4 headline measured cells. Then P7 NRTF 0.2.0* 1.9679, P7 RTF 0.3.0 2.0914, BYTE_260 2.9213. P8 RTF/NRTF not measured.
- **GSM8K, all 14 measured rows:** the lowest observed BPB is the separate P6 E3 `BPE_2K_CAP_7M` 600-step control at **1.789767 +/- 0.005968** (n=3, 7,107,840 total params, 2.463 epochs, GSM8K only). E3 matches total parameters only and **architecture is NOT matched** (shared core 6,452,480 vs RTF_FLAT 3,225,088); the 484-step E3 row is 1.874929. This is not a headline arm or a controlled tokenizer-family win.
- **CPython Stdlib:** **NRTF 0.3.0* 1.8010** is the lowest observed (P8, n=3, non-canonical, 1.42x P6 BPE_2K parameters, fewer epochs 1.381 vs 1.619, P6 BPE reference carried forward, different phase/harness, scored-token protocol). Then BPE_2K 1.9255, NRTF 0.2.0* 1.9898, RTF 0.4.0 2.0193, RTF 0.3.0 2.7592, BYTE 2.8794.
- **MBPP:** **NOT MEASURED** for any arm.
- Across datasets, BPE_2K has the lowest headline GSM8K BPB (E3 control lower overall) and NRTF 0.3.0* the lowest observed CPython BPB under unmatched conditions. That is not a cross-dataset winner.

### Q9. Is the BPB comparison fair?

**Answer: No, not as a matched-budget or architecture-controlled causal comparison; only as a provenance-labelled descriptive evidence table over scored tokens against raw test bytes.**

- Measured BPB cells span **3.29M–13.08M parameters** (3.98x), **0.552–2.465 corpus epochs** (4.46x), **n=5 vs n=3**, and **different phases/harnesses/architectures**. P6 BYTE/BPE are carried forward, not P8 joint runs. NRTF 0.3.0* has 1.42x the P6 BPE_2K reference's parameters (5,322,240 vs 3,749,376) and fewer epochs (1.381 vs 1.619).
- BPB evaluation protocol (M5): per-document 256-token non-overlapping chunks, chunks <2 tokens dropped, shifted target never scores the first token of each chunk, context resets at chunk boundaries, all raw UTF-8 test bytes remain in the denominator (GSM8K 729,560; CPython 1,301,038); 0.396%-0.607% of test tokens excluded across the 14 BPB-measured rows (up to 0.981% including the lossy no-BPB arms). It is **BPB over scored tokens against raw test bytes**, not a complete raw-stream likelihood; no rescoring.
- P7 RTF LM runs used a different tokenizer fit (`split_subwords=False`; vocab 11,996/29,629; scored 708,120/1,547,892) from the exact_ws benchmark (`split_subwords=True`; vocab 12,002/21,706; benchmark-encoded 711,514/1,466,002), so token streams differ; disclosed and not rescored.
- Lossy arms are correctly excluded from BPB (`NOT_COMPARABLE_LOSSY`).
- Equal-epoch/exposure (E2) and total-parameter-matched (E3) controls exist only for Phase 6 GSM8K; E2 steps/warmup/schedules differ (1,104/484/701/421; warmup 110/48/70/42), E3 architecture is not matched, and both partly involve lossy RTF/NRTF.
- No confidence intervals, no paired cross-phase tests, no equivalence test.
- The exact warning is present on Fig02 (chart/SVG) and in the BPB table's rank-warning column for all 10 ranked rows: "These measurements are not a fully matched-budget, equal-exposure comparison. Numerical ranking does not establish tokenizer superiority." (The Fig02 source CSV carries plotted values, not warning prose.)
- BPB values answer "what was observed under these conditions", not "which tokenizer is better".
- BPE_2K's CPython BPB is from a P6 carried-forward run; NRTF 0.3.0*'s lower value is on 5,322,240 params vs 3,749,376, 1.381 vs 1.619 epochs, different phase/harness, non-canonical. The comparison is not matched.

### Q10. Structural-tag inflation

**Answer:** Confirmed and large; it is a first-class limitation.

- RTF_FLAT P6 structural share: **49.9538%** GSM8K, **50.1557%** CPython.
- Structural top-1 accuracy: 83.00% / 74.13%; overall top-1 57.39% / 55.67%; value-known accuracy only **31.91% / 40.10%**.
- RTF 0.3.0 P7 structural share: 50.0566% / 50.1873%; structural top-1 87.1709% / 90.5886%; value-known 53.01% / 32.87%.
- RTF 0.4.0 P8 CPython: structural share 50.1811%, structural top-1 mean 79.78%, overall 61.09%, value-known 42.27%.
- BYTE, BPE and NRTF have 0% structural positions.
- Therefore RTF overall top-1 accuracy cannot be compared with BPE/BYTE/NRTF overall accuracy. `value_known_acc` is a **tokenization-dependent descriptive content-position accuracy** (excludes structural T/R and UNK/special positions; target counts and denominators differ across arms, e.g. P6 GSM8K RTF_FLAT 201,226/411,528 vs BYTE_260 727,372/728,686 vs BPE_2K 249,841/251,156; P8 CPython RTF 0.4.0 450,079/903,790 vs NRTF 0.3.0* 524,163/524,342), not a "fair" or "only defensible" cross-architecture metric and not a ranking basis. BPB on lossless arms is over scored tokens against raw test bytes (256-token chunks, first token of each chunk unscored, all raw bytes in denominator; no rescoring), confounded by parameters/exposure/harness/architecture. Neither converts the other.

### Q11. Are the existing charts accurate?

**Answer: Numerically accurate but provenance-inconsistent.**

- Four headline existing charts reviewed (`ToycStyle_Fig09`, `ToycStyle_Fig10`, `RemFig4`, `CompFig12`) plus related P6/P7/P8 charts: all checked values match evidence.
- Strengths: honest numbers, RTF BPB left blank where not comparable, unmatched-budget notes on Fig09, non-canonical footer on Fig10.
- Weaknesses: undefined `*` in Fig09/Fig12; NRTF non-canonical status absent from Fig09 right panel and Fig12; P6 BYTE/BPE carried-forward provenance not explicit in Fig09/RemFig4; epochs/n not disclosed; lossy arms mixed with exact arms in Fig09's token panel; generic CSV headers and footer claims outside CSV in RemFig4/Fig10; no exact Phase 10 warning on older BPB figures.
- No existing chart was edited or deleted. Phase 10's new charts provide corrected, fully sourced alternatives.

### Q12. Are the new Phase 10 charts accurate?

**Answer: Yes, validated 10/10 with 0 failed checks.**

- 10 charts, each with 300 DPI PNG (verified via `pHYs` 299.9994) + SVG + source CSV.
- Independent validator `Scripts/validate_phase10.py`: **1,097 checks, 0 failed**; **665 evidence/derived checks, 0 failed** = 606 value-vs-evidence + 59 derived consistency, comprising 659 numeric evidence records + 6 boolean consistency records; **376/376 plotted values match source CSV**; exact Fig02 warning verified verbatim in the chart/SVG (chart validator) and in the BPB-table rank-warning column (table validator; the Fig02 source CSV carries values, not warning prose); missing values labelled (`provenance_type=NOT_MEASURED`), lossy/lossless separated, NRTF flagged non-canonical; P7 RTF tokenizer-fit mismatch, Fig06 qualifier and Fig08 chunking/E3 disclosures present; Fig09 denominator caveat present.
- Comparison tables: `PHASE10_MASTER_COMPARISON.csv` (28 rows, 10 arms) and `PHASE10_BPB_COMPARISON.csv` (28 rows; 14 MEASURED, 8 NOT_MEASURED, 6 NOT_COMPARABLE_LOSSY) pass **36/36** checks.
- Residual limitation: validation proves fidelity to evidence and presence of required disclosures, not adequacy of the underlying design.

### Q13. Is the engineering / negative-result paper ready?

**Answer: Conditionally ready, with mandatory disclosures.**

A viable paper exists around: making structured tokenizers (RTF 0.3.0/0.4.0, NRTF 0.2.0*/0.3.0*) byte-exact and zero-OOV; recovering pure-Python throughput; demonstrating 1,755/1,755 exact reconstruction; and showing the negative/methodological result that structural-tag inflation and unmatched parameter budgets/architectures and exposure overturn naive accuracy/BPB comparisons, with RTF not beating the BPE_2K reference on BPB or density. The paper must disclose that BPB is over scored tokens against raw test bytes (256-token chunks, first token of each chunk unscored, all raw bytes in denominator; 0.396%-0.607% tokens excluded across the 14 BPB-measured rows, up to 0.981% including lossy no-BPB arms; no rescoring) and that P7 RTF LM runs used a different tokenizer fit (`split_subwords=False`; vocab 11,996/29,629 vs 12,002/21,706; scored 708,120/1,547,892 vs benchmark 711,514/1,466,002).

Conditions: exact unmatched-budget warning (chart/SVG + BPB rank-warning column), P6 carried-forward disclosure, lossy/lossless separation, NRTF non-canonical/G14 disclosure, MBPP/P8-GSM8K LM absence, n=3/seed-SD-only statistics, fallback rates, single-host and pure-Python-vs-Rust caveats, structural-inflation treatment, descriptive `value_known_acc` with target counts/denominators (not a fairness anchor), BPB protocol and P7 tokenizer-fit disclosures, E3 total-parameter-matched-only/architecture-unmatched wording, E2 schedule confound, and correct lowest-BPB scope (E3 1.7898 lowest observed GSM8K overall vs BPE_2K 1.9024 lowest headline). With these, it is publishable as an engineering/negative-result paper. Without them, it is not.

### Q14. Is a superiority claim ready?

**Answer: No. Not supported and not publishable in current form.**

No RTF-over-BPE superiority claim is supported on any measured BPB or token density. No general NRTF-over-BPE claim is supported: the single CPython BPB observation (1.8010 vs 1.9255) is unmatched — phase/harness differ, parameters are 5,322,240 vs 3,749,376 (1.42x BPE), epochs are fewer (1.381 vs 1.619), the BPE reference was not jointly re-run, n=3 vs n=5, NRTF is non-canonical, and BPB is over scored tokens against raw test bytes with no P8 GSM8K/MBPP. E3's near tie is not a win and its architecture is not matched. No cross-dataset winner exists. Any claim that overall top-1 accuracy favors RTF is invalid due to structural inflation; `value_known_acc` is descriptive and tokenization-dependent, not a fairness anchor.

**Superiority readiness status:** `NOT_READY — BLOCKED BY B-01/B-02/B-03/B-05`.

### Q15. Single most important missing experiment

**Answer:** A **joint, pre-registered, matched-parameter-budget, matched-architecture, equal-exposure, multi-seed LM comparison across BYTE, BPE, RTF exact and NRTF exact (where governance permits) on all three datasets (GSM8K, CPython Stdlib, MBPP) in one harness**, with the same codebase/split/evaluation, matched parameter budgets and architecture controls (e.g. one budget at BPE's capacity and one at the largest arm's capacity), matched byte/token exposure and optimizer schedule, and a complete raw-stream BPB evaluation protocol, plus NRTF canonical-rights clearance as a pre-condition for including NRTF in any publication claim.

Why: it addresses the core causal question (tokenizer effect), fills the missing MBPP and P8 GSM8K LM, removes P6 carry-forward and harness mismatch, and tests whether NRTF 0.3.0*'s CPython BPB observation replicates. Not authorized in Phase 10.

### Q16. Next steps without changing architecture

**Answer:** The following steps require **no architecture change** and can be undertaken only under separate authorization where they involve new runs:

1. **Governance:** resolve or explicitly waive NRTF identity/rights (G14) before any NRTF external publication; otherwise restrict public claims to RTF + BYTE/BPE.
2. **Pre-registration:** write an analysis plan fixing hypotheses, sample sizes, CIs/paired tests/equivalence margins, and the exact warning/disclosure template.
3. **Matched-budget experiment (new authorization required):** joint harness run as in Q15, with BPE/BYTE rerun and MBPP included; keep frozen tokenizer versions unchanged.
4. **Statistics on existing data:** where valid (within-phase paired seeds), compute confidence intervals and effect sizes; do not run invalid cross-phase paired tests.
5. **Same-harness throughput with a native BPE baseline (new benchmark authorization):** rerun BYTE/BPE in the P8 harness so throughput is internal to one harness; optionally compare optimized implementations without changing tokenizer algorithms.
6. **Publication packaging:** use Phase 10 charts/tables (validated) and the existing-chart review to avoid reusing old figures unedited; frame as engineering/negative-result paper.
7. **Preserve history:** keep Phase 6/7/8 raw evidence untouched; append any new phase under new versioned directories.
8. **Do not authorize Phase 9 as an architecture change:** Phase 9 remains unauthorized; any future work should be explicitly scoped and separately authorized.

---

## 3. Bottom-line comparative summary

| Question | Defensible answer |
|---|---|
| Losslessness on tested corpora | BYTE, BPE, RTF 0.3.0/0.4.0 exact, NRTF 0.2.0*/0.3.0* exact: 100% / 0% OOV; RTF 0.2.1, NRTF 0.1.0*, RTF struct_bf: lossy, excluded |
| Token density winner | **BPE** on all three datasets (0.3300–0.4118 tok/B); NRTF closest (1.23x–1.52x BPE); RTF 2.11x–2.97x BPE |
| GSM8K BPB | **BPE_2K 1.9024** lowest among 4 headline cells; lowest observed overall is P6 E3 `BPE_2K_CAP_7M` 1.7898 (total-parameter-matched only, architecture NOT matched; 2.463 epochs; n=3; GSM8K only); P7 RTF 0.3.0 2.0914; P7 NRTF 0.2.0* 1.9679; P8 not measured |
| CPython BPB | **NRTF 0.3.0* 1.8010** lowest observed (non-canonical, unmatched: 1.42x BPE_2K params, fewer epochs, P6 reference carried forward, scored-token protocol); BPE_2K 1.9255; RTF 0.4.0 2.0193 |
| MBPP BPB | **NOT MEASURED** |
| Best P8-controlled lossless encode/decode | **NRTF 0.3.0*** (encode 8.67–12.28 MB/s; decode 14.61–22.28 MB/s) |
| Best P6 reference encode/decode | **BYTE_260** (encode 46.50–52.26 MB/s; decode 20.14–21.68 MB/s); no cross-harness rank |
| Structural inflation | ~50% of RTF scored positions are structural; RTF overall accuracy not comparable; `value_known_acc` is a descriptive tokenization-dependent content metric with differing denominators, not a fairness anchor |
| Overall winner | **None**; no combined score; multidimensional trade-off |
| Superiority claim | **Not supported** |

---

## 4. Recommendation

1. **Accept the audit** as complete with documented limitations, subject to the post-review correction statuses in Section 6.
2. **Publish only the bounded engineering/negative-result account** if publication is desired, with all mandatory disclosures.
3. **Do not claim tokenizer superiority** and do not present NRTF as canonical.
4. **Treat the matched-budget, matched-architecture multi-corpus experiment (Q15) as the gating experiment** for any future superiority claim; it requires separate authorization.
5. **Use Phase 10's 10 validated charts, 36/36-checked master/BPB tables** and limitation register for any internal or external presentation; do not alter historical charts or raw evidence.

---

## 5. Formal decision record

| Field | Value |
|---|---|
| Audit verdict | `RESEARCH_EVIDENCE_AUDIT_COMPLETE_WITH_LIMITATIONS` |
| BPB audit status | `PASS_WITH_DOCUMENTED_LIMITATIONS` (after correction of M5 protocol disclosure, P7 fit mismatch, E3 wording, E2 share/schedule confound, NOT_MEASURED metadata and rank warning) |
| Existing charts status | `ACCURATE_BUT_PROVENANCE_INCONSISTENT` |
| New chart validation | `PASS` — 10/10 charts, 1,097/1,097 checks, 665 evidence/derived (606 value + 59 derived; 659 numeric + 6 boolean records), 376/376 plotted values, 0 failed |
| Table validation | `PASS` — 36/36 checks, 0 failed (master 28×43; BPB 28×29; 14 MEASURED / 8 NOT_MEASURED / 6 NOT_COMPARABLE_LOSSY) |
| Methodological fairness verdict | `PARTIALLY_FAIR_BUT_HONESTLY_BOUNDED` (honestly bounded, only partly controlled; not a controlled tournament) |
| Publication readiness | Engineering/negative-result: `CONDITIONALLY_READY`; superiority: `NOT_READY`; canonical NRTF: `BLOCKED` |
| NRTF governance | `NON_CANONICAL_INTERNAL_PROTOTYPE_0_1_0/0_2_0/0_3_0`; `P8-CLM-08 NOT_VALIDATED`; G14 `PARTIAL` |
| Most important missing experiment | Joint matched-parameter-budget, matched-architecture, equal-exposure, multi-seed, multi-corpus lossless LM comparison with complete raw-stream BPB protocol (Q15) |
| Reviewer record | `PHASE10_METHODOLOGICAL_FAIRNESS_AUDIT.md` Section 10: R1 initial `PASS_WITH_MINOR_ISSUES` -> re-review `PASS`; R2 initial `FAIL — MAJOR CORRECTIONS REQUIRED` -> re-review `CONDITIONAL PASS`, follow-ups verified N1-N5, final governance closed; R3 initial `PASS_WITH_BOUNDED_LIMITATIONS` (conditional) -> re-review confirmed minor fixes, N-1 follow-up verified, final governance closed. 28 findings/items (R1 5, R2 14, R3 9), all final `Corrected and verified`. |
| Manifest | `PHASE10_MANIFEST.sha256` — 62 entries covering all final Phase 10 deliverables except itself and transient cache; generated and independently verified 2026-12-22: 0 missing, 0 extra, 0 SHA-256 mismatches (Section 6.4). |
| Phase 9 | **Not authorized** |
| Historical evidence modified | **No** |
| Training/benchmarks/packages/Git/publishing performed | **No** |

---

## 6. Post-review correction status

Three read-only critical reviewer sessions were conducted: initial reviews on 2026-12-20, followed by post-correction re-reviews by R2 on 2026-12-21 and R1/R3 on 2026-12-22. Full findings, disagreements, resolutions and checks are recorded in `PHASE10_METHODOLOGICAL_FAIRNESS_AUDIT.md` Section 10. **All 28 findings/items are finally classified `Corrected and verified`; none remains `Partially corrected`, `Unresolved` or `Not independently verified`.** Interim statuses at re-review (R2 M1 partially corrected; R3 M-1/M-2 pending) are preserved below and were closed by finalization.

### 6.1 Reviewer 1 — initial verdict `PASS_WITH_MINOR_ISSUES`; re-review verdict `PASS`

| ID | Finding | Final classification | Resolution and verification |
|---|---|---|---|
| R1 M1 | Shared-core/vocab-only parameter statement overgeneralized to E3 | **Corrected and verified** | E3 shared core 6,452,480 (total 7,107,840), architecture not matched; baseline 3,225,088 retained for non-E3 arms. Verified against raw E3 config/runs and Fig08. |
| R1 M2 | Lowest-BPB summaries omitted control arms | **Corrected and verified** | Four headline GSM8K cells / 14 measured rows scope enforced; E3 600-step 1.7898 and 484-step 1.8749 surfaced with caveats. |
| R1 M3 | `NOT_MEASURED` rows had measured-style provenance | **Corrected and verified** | B04, B06, B13-B18 now use `provenance_type=NOT_MEASURED`, expected-condition/no-run text and complete absence-check references. |
| R1 M4 | Validation export omitted six boolean checks | **Corrected and verified** | `evidence_value_checks.csv` 665 = 606 value + 59 derived (659 numeric + 6 boolean); 1,097 total checks, 0 failed. |
| R1 M5 | Fig02 MBPP callout occluded rotated labels | **Corrected and verified** | Callout repositioned; current Fig02 PNG visually confirmed clear. |

### 6.2 Reviewer 2 — initial verdict `FAIL — MAJOR CORRECTIONS REQUIRED`; re-review `CONDITIONAL PASS`

| ID | Finding | Final classification | Resolution and verification |
|---|---|---|---|
| R2 M1 | Claimed completed reviewer record while Section 10 was a placeholder | **Corrected and verified** | **Partially corrected** at R2 re-review pending Section 10, this Section 6 and manifest; all completed 2026-12-22 and verified (Sections 10 and 6.4). |
| R2 M2 | Phase 8 reversed NRTF 0.3.0 parameter/epoch comparison | **Corrected and verified** | NRTF 5,322,240 params (1.42x BPE), +41.95%, and fewer epochs (1.380747 vs 1.619465); wording bounded to lowest observed. Verified by R2. |
| R2 M3 | E3 "capacity-matched", wrong `n_layer`, shared-core claim | **Corrected and verified** | Relabelled total-parameter-matched only / architecture NOT matched; `n_layers=5`; shared core 6,452,480 vs 3,225,088; embedding/head 655,360 vs 3,867,648. Verified by R2. |
| R2 M4 | `value_known_acc` called fair/only defensible | **Corrected and verified** | Relabelled tokenization-dependent descriptive content-position accuracy with target counts/denominators; removed as fairness anchor or ranking basis. Verified by R2. |
| R2 M5 | BPB first-token exclusion/256-token chunk protocol undisclosed | **Corrected and verified** | Protocol disclosed everywhere; metric relabelled BPB over scored tokens against raw test bytes; excluded range 0.396%-0.607% across 14 measured rows, up to 0.981% including lossy no-BPB arms; no rescoring. Verified by R2. |
| R2 m1 | E2 optimizer-step/warmup/schedule confound undisclosed | **Corrected and verified** | Steps 1,104/484/701/421 and warmup 110/48/70/42 disclosed; E2 limited to epochs/exposure matching. Verified by R2. |
| R2 m2 | E2 structural shares blank for B25/B26 | **Corrected and verified** | Populated 49.953830602048946% and 0.0%; table validation passes. Verified by R2. |
| R2 m3 | Fig06 "Matched-Budget" naming overstated | **Corrected and verified** | Steps-matched / total-parameter-matched only / architecture NOT matched qualifier added; legacy stem documented. Verified by R2. |
| R2 m4 | P7 "dramatically outperforming BYTE_260" unflagged | **Corrected and verified** | Flagged as cross-budget/cross-phase descriptive, not matched-budget superiority; P7 tokenizer-fit mismatch disclosed. Verified by R2. |
| R2 N1 | "four lossy rows" listed six IDs | **Corrected and verified** | Now six lossy rows representing four unique dataset x tokenizer streams. Verified by R2. |
| R2 N2 | Protocol claimed to be repeated in every CSV row / residual CSV-notes wording | **Corrected and verified** | Now located in Section 1.1, chart footnotes and reading notes; CSV rows carry row-specific caveats only. R2 verified both residual edits. |
| R2 N3 | Aggregate excluded-token range conflated lossy arms | **Corrected and verified** | Uniformly 0.396%-0.607% across 14 BPB-measured rows; up to 0.981% including lossy no-BPB arms. Verified by R2. |
| R2 N4 | NRTF epoch comparator ambiguous | **Corrected and verified** | Comparator named: NRTF 1.381 fewer than P6 BPE 1.619, more than RTF 0.880. Verified by R2. |
| R2 N5 | N4 edit misattributed NRTF 0.2.0* GSM8K BPB to NRTF 0.3.0* | **Corrected and verified** | NRTF 0.3.0* GSM8K is `NOT MEASURED`; P7 NRTF 0.2.0* 1.9679 attributed separately. Verified by R2. |

R2's re-review verdict was `CONDITIONAL PASS — substantive corrections verified; minor defects and governance finalization required.` Its follow-ups verified N1-N5 and the residual wording fixes; final governance completion was then verified directly in Section 6.4.

### 6.3 Reviewer 3 — initial verdict `PASS_WITH_BOUNDED_LIMITATIONS` (conditional); re-review same bounded verdict with pending governance items

| ID | Finding | Final classification | Resolution and verification |
|---|---|---|---|
| R3 M-1 | Manifest claimed but absent | **Corrected and verified** | Pending at R3 re-review; manifest generated 2026-12-22 and independently verified: 62 entries, 0 missing/extra/hash mismatches (Section 6.4). |
| R3 M-2 | Reviewer record absent while reports claimed it | **Corrected and verified** | Pending at R3 re-review; actual Section 10 here and this Section 6 populated; no fabricated participation. |
| R3 m-1 | Exact Fig02 warning absent from BPB CSV rank-warning field | **Corrected and verified** | Exact sentence added to all 10 ranked BPB rows; table validator checks it; R3 verified. |
| R3 m-2 | Validation accounting inconsistencies; 158-row total | **Corrected and verified** | Reconciled 168 source rows; 1,097 checks; 665 = 606+59 (659 numeric + 6 boolean); 376/376 plotted; 36/36 tables. R3 verified. |
| R3 m-3 | Hardcoded stale validation timestamp | **Corrected and verified** | Validator emits actual run time with timezone; R3 verified dynamic code; final timestamp in `Validation/validation_summary.json`. |
| R3 m-4 | Catalog claimed identical CSV/PNG/SVG stems | **Corrected and verified** | Three source-CSV stem exceptions explicitly documented; file mappings consistent. R3 verified. |
| R3 m-5 | "NRTF wins CPython" shorthand | **Corrected and verified** | Replaced with lowest-observed/unmatched-condition wording; R3 scan found no forbidden phrasing. |
| R3 N-1 | Nine statements claimed exact warning in Fig02 source-CSV metadata | **Corrected and verified** | All corrected to chart/SVG and BPB rank-warning column only; Fig02 CSV documented as values/numeric fields only. R3 follow-up confirmed `Corrected and verified`, no residual defect. |
| R3 N-2 | Claims that BPB protocol disclosure was in CSV notes/metadata | **Corrected and verified** | Corrected to Section 1.1, chart footnotes and reading notes; CSVs carry caveats/values only. R3 verified. |

### 6.4 Final validation, manifest and verdict closure

- **Chart validator final run:** `Scripts/validate_phase10.py` — 10/10 charts PASS, 1,097 checks, 0 failed; 665 evidence/derived checks = 606 value-vs-evidence + 59 derived consistency (659 numeric + 6 boolean records); 376/376 plotted values match CSV; exact Fig02 warning verified; artifacts in `Validation/validation_summary.json`, `Validation/all_checks.csv`, `Validation/evidence_value_checks.csv`, `Validation/plotted_values_check.csv`, `PHASE10_CHART_VALIDATION.csv`.
- **Table validator final run:** `Scripts/validate_phase10_tables.py` — 36/36 checks PASS, 0 failed; master 28 x 43, BPB 28 x 29, 14 MEASURED / 8 NOT_MEASURED / 6 NOT_COMPARABLE_LOSSY; artifacts in `Validation/table_validation_summary.json` and `Validation/table_validation_checks.csv`.
- **Manifest:** `PHASE10_MANIFEST.sha256` covers 62 files (all deliverables except itself and transient cache) and was verified in an independent read-only pass on 2026-12-22: 62 entries, 62 present, 0 missing, 0 extra, 0 SHA-256 mismatches. Generation/verification date is also reflected by the manifest file timestamp.
- **Closure:** No critical or major finding and no reporting/minor finding is unresolved. All 28 findings/items are `Corrected and verified`. Residual limitations (unmatched parameter budgets/architecture/exposure, incomplete MBPP and P8 GSM8K LM coverage, carried-forward P6 baselines, n=3 vs n=5, scored-token BPB protocol, non-canonical NRTF with G14 PARTIAL and P8-CLM-08 NOT_VALIDATED) are scientific/design/governance limits of the existing evidence, not uncorrected audit defects. The verdict `RESEARCH_EVIDENCE_AUDIT_COMPLETE_WITH_LIMITATIONS` is therefore supported; `RESEARCH_EVIDENCE_AUDIT_COMPLETE` is not justified because those limitations block unrestricted or superiority claims; `RESEARCH_EVIDENCE_AUDIT_REQUIRES_REMEDIATION` is not warranted because all reviewer findings requiring correction were corrected and verified. No Phase 9 authorization is implied.
