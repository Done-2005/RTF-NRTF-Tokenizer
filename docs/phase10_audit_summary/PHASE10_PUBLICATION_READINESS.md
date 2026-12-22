# Phase 10 - Publication Readiness Assessment

**Audit:** Phase 10 Comprehensive RTF/NRTF Research Audit  
**Question:** What can be published responsibly from the existing Phase 6/7/8 evidence, under what conditions, and what is blocked?  
**Status:** Assessment only. Phase 10 did not publish, submit, push or authorize Phase 9.

---

## 1. Readiness verdicts by paper type

| Paper type | Verdict | Reason |
|---|---|---|
| **Engineering + negative-result / methodology paper** | `CONDITIONALLY_READY` | The lossless engineering work, remediation controls, structural-inflation diagnosis and honest negative BPB results are strong, validated and publishable if all limitations are stated and no superiority claim is made. |
| **Tokenizer-superiority paper (RTF or NRTF over BPE)** | `NOT_READY` | Core blocker B-01: no matched-parameter-budget, equal-exposure, matched-architecture, same-harness comparison across all four families; incomplete LM coverage; NRTF non-canonical. |
| **Canonical NRTF / production tokenizer paper** | `BLOCKED` | NRTF is `NON_CANONICAL_INTERNAL_PROTOTYPE_0_1_0/0_2_0/0_3_0`; Phase 8 claim `P8-CLM-08` is `NOT_VALIDATED`; gate G14 is `PARTIAL` for rights/identity. |
| **Comprehensive tokenizer benchmark paper** | `NOT_READY` | Coverage gaps (no MBPP LM, no P8 GSM8K LM, no P8 BYTE/BPE), harness mismatch, parameter/architecture/exposure confounds, and BPB numerator coverage limited to scored tokens. |
| **Phase 8 engineering closure report / reproducibility artifact** | `READY_AS_BOUNDED_ENGINEERING_RECORD` | 1,755/1,755 exact reconstruction, 0% OOV, controlled benchmark, tests, manifests, independent review; bounded by single host, pure-Python limits and NRTF governance. |
| **Phase 10 audit + chart/table artifact** | `READY_AS_RESEARCH_AUDIT` | 10/10 charts validated, 36/36 table checks, full provenance, no historical edits; SHA-256 manifest covers 62 files and was independently verified 2026-12-22 (0 missing/extra/hash mismatches), recorded in `PHASE10_FINAL_DECISION.md` Section 6.4. |

**Overall publication readiness category:** `ENGINEERING_AND_NEGATIVE_RESULTS_READY_WITH_DISCLOSURES; TOKENIZER_SUPERIORITY_NOT_READY`.

---

## 2. What can responsibly be claimed

### Allowed claims (with stated bounds)

1. **Byte-exactness of exact versions.** RTF 0.3.0 and 0.4.0 exact, and NRTF 0.2.0* and 0.3.0* exact, reconstructed 100% of tested documents (1,755/1,755; 1,319 GSM8K + 179 CPython + 257 MBPP) with SHA-256 parity and 0% OOV on the defined corpora.
2. **Adversarial robustness in the tested set.** The separate final technical audit passed 13/13 adversarial cases including NUL, binary bytes, lone-surrogate rejection and malformed streams.
3. **Engineering improvement P7 -> P8 within the P8 harness.** RTF 0.4.0 improved CPython encode 2.66 -> 5.23 MB/s, decode 4.18 -> 12.73 MB/s, tokens/byte 1.1268 -> 0.6975, fallback 31.54% -> 4.73%; NRTF 0.3.0* improved encode 9.62 -> 12.28 MB/s, decode 5.61 -> 22.28 MB/s, tokens/byte 0.5108 -> 0.4047, fallback 29.98% -> 17.09%.
4. **NRTF 0.3.0* was the fastest exact arm in the P8 controlled harness** on all three datasets for encode and decode. Bound to P8 harness, pure-Python implementations and single host.
5. **Structural-tag inflation.** RTF overall top-1 accuracy is inflated by ~50% structural positions; `value_known_acc` is a tokenization-dependent descriptive content-position accuracy with different target counts/denominators across arms, not a "fair" or "only defensible" cross-architecture metric and not a ranking basis. This is a methodological finding of general interest for structured/tagged tokenizers.
6. **Negative BPB result for RTF vs BPE.** On every measured BPB cell, RTF is worse (higher BPB) than the BPE_2K reference. RTF 0.4.0 CPython 2.0193 vs BPE_2K P6 reference 1.9255. BPB is over scored tokens against raw test bytes (256-token chunks, first token of each chunk unscored, all raw test bytes in denominator; no rescoring).
7. **Observed NRTF CPython BPB result with heavy caveats.** NRTF 0.3.0* recorded 1.8010 BPB on CPython Stdlib, the lowest observed among measured rows; it uses 5,322,240 params (1.42x the P6 BPE_2K reference's 3,749,376), 1.381 epochs vs 1.619 (fewer epochs), different phase/harness, P6 BPE carried forward, scored-token BPB protocol, and non-canonical status. No general, matched-budget or causal superiority claim.
8. **BPE_2K is the strongest headline lossless density baseline and has the lowest BPB among the 4 headline GSM8K measured cells** (0.3300-0.4118 tokens/byte; GSM8K BPB 1.9024). The separate P6 E3 control `BPE_2K_CAP_7M` records the lowest observed GSM8K BPB overall at 1.7898 (GSM8K only; 7,107,840 total params; total-parameter-matched only, architecture NOT matched; 2.463 epochs; n=3).
9. **Methodological lesson.** Fixed-step comparisons with unmatched parameter budgets/architectures and exposure, and structural tags in overall accuracy, can mislead; remediation controls (E2 equal epochs/token exposure with differing optimizer steps/warmup/schedules; E3 total-parameter-matched only, architecture not matched; descriptive value-known decomposition) materially change conclusions.
10. **Reproducibility.** Seeds, manifests, source CSVs, validation checks (1,097 chart checks = 665 evidence/derived [606 value-vs-evidence + 59 derived consistency; 659 numeric + 6 boolean records] + 36 table checks, 0 failed) and protected inventories support reproducibility on the same host.

### Prohibited claims

| Prohibited claim | Why |
|---|---|
| "RTF/NRTF outperforms BPE as a tokenizer" | No matched-parameter-budget/architecture lossless LM comparison; RTF worse on all measured BPB and tokens/byte; NRTF records one lower CPython BPB under unmatched conditions. |
| "NRTF is the best tokenizer" | Single unmatched CPython BPB observation (1.42x BPE params, fewer epochs, different phase/harness, scored-token protocol); non-canonical; no GSM8K P8; no MBPP. |
| "RTF overall accuracy beats BPE" | Structural inflation; `value_known_acc` is a descriptive, tokenization-dependent content metric with differing denominators, not a fairness anchor, and is not BPB. |
| "NRTF is a canonical/production release" | `P8-CLM-08` NOT_VALIDATED; G14 PARTIAL. |
| "NRTF/RTF are faster than BPE in general" | Different harness/implementation/corpus slice; P6 vs P8 not cross-ranked. |
| "Lossy RTF 0.2.1 / NRTF 0.1.0 are more token-efficient" | Lossy, 0% byte-exact, high OOV. |
| "Phase 6 600-step table is a controlled comparison" | Params up to ~12x, epochs 0.55-4.41, lossy arms. |
| "E3 matches model capacity/architecture" | E3 matches total parameters only (7,107,840 vs 7,092,736); architecture is NOT matched (shared core 6,452,480 vs 3,225,088). |
| "BPB is a complete raw-stream likelihood" | Stored BPB uses 256-token non-overlapping chunks; first token of each chunk is never scored while all raw test bytes remain in the denominator; 0.396%-0.607% tokens excluded across the 14 BPB-measured rows (up to 0.981% including lossy no-BPB arms); no rescoring. |
| "P7 RTF LM is the exact_ws benchmark tokenizer fit" | P7 RTF LM fit used `split_subwords=False` (vocab 11,996/29,629); exact_ws benchmark used `split_subwords=True` (12,002/21,706); token streams differ. |
| "MBPP LM performance is..." | NOT MEASURED. |
| "P8 GSM8K BPB is..." | NOT MEASURED. |
| "Significant" / "proven" causal differences | n=3, no paired cross-phase tests or CIs. |

---

## 3. Mandatory disclosures for any publication

Every manuscript, abstract, figure caption or slide deck derived from this evidence must include the following, adapted to the format but not omitted:

1. **Unmatched-budget warning** for BPB charts/tables, verbatim or equivalent: "These measurements are not a fully matched-budget, equal-exposure comparison. Numerical ranking does not establish tokenizer superiority."
2. **P6 BYTE/BPE carried-forward status:** they are Phase 6 reference baselines, not joint Phase 8 runs; throughput uses a different harness/corpus slice.
3. **Lossy/lossless separation:** RTF 0.2.1, NRTF 0.1.0 and RTF struct_bf are lossy; no BPB and no lossless decode comparison.
4. **NRTF governance status:** `NON_CANONICAL_INTERNAL_PROTOTYPE_*`; canonical identity/rights NOT_VALIDATED; G14 PARTIAL.
5. **Coverage gaps:** LM runs only on GSM8K + CPython (P6/P7) and CPython only (P8); no MBPP LM; no P8 GSM8K LM.
6. **Structural-tag inflation:** RTF overall accuracy is not comparable to BPE/BYTE overall accuracy; `value_known_acc` is a tokenization-dependent descriptive content-position accuracy with differing target counts/denominators, not a fairness anchor or ranking basis.
7. **Parameters and exposure:** report params, epochs and n alongside BPB; note they differ. NRTF 0.3.0* has 1.42x the P6 BPE_2K reference's parameters (5,322,240 vs 3,749,376) and fewer epochs (1.381 vs 1.619). E3 matches total parameters only and NOT architecture (shared core 6,452,480 vs 3,225,088). E2 matches epochs/token exposure only, not optimizer steps/warmup/schedules (1,104/484/701/421 steps; warmup 110/48/70/42).
8. **n and statistics:** n=5 (P6 reference) vs n=3 (P7/P8); SD is seed SD on one split; no significance claims.
9. **Fallback:** exactness relies on UTF-8 byte fallback (3.73%-24.28%); zero OOV does not mean zero fallback.
10. **Single host and implementation language:** throughput measured on one Windows host; BPE Rust vs pure-Python RTF/NRTF; not algorithmic upper bounds.
11. **P7 DEF-P7-01:** historical raw JSON mislabels NRTF runs; corrected only in Phase 10 presentation and Phase 8 writer.
12. **Historical evidence preserved:** no rewriting of Phase 6/7/8 raw records.
13. **BPB evaluation protocol:** stored BPB is over scored tokens against raw test bytes — per-document 256-token non-overlapping chunks, chunks <2 tokens dropped, first token of every chunk never scored, context resets at chunk boundaries, all raw UTF-8 test bytes in the denominator; 0.396%-0.607% of test tokens excluded across the 14 BPB-measured rows (up to 0.981% including lossy no-BPB arms); not a complete raw-stream likelihood; no rescoring. State raw byte counts (GSM8K 729,560; CPython 1,301,038) and per-arm excluded counts where relevant.
14. **P7 RTF tokenizer-fit mismatch:** P7 RTF LM runs used `split_subwords=False` (vocab 11,996 GSM8K / 29,629 CPython; scored 708,120 / 1,547,892) while P7 intrinsic/P8 benchmark `RTF_0_3_0_exact_ws` uses `split_subwords=True` (12,002 / 21,706; benchmark-encoded 711,514 / 1,466,002); no rescoring, so P7->P8 RTF changes combine tokenizer-fit, parameter and exposure changes.
15. **E2 schedule confound:** E2 equalises epochs/token exposure only; optimizer steps (1,104/484/701/421), warmup (110/48/70/42) and cosine horizons differ; structural share is 49.953831% for RTF_FLAT and 0% for the other E2 arms.
16. **Lowest-BPB scope:** the lowest observed GSM8K BPB overall is the P6 E3 `BPE_2K_CAP_7M` 600-step control at 1.7898 (total-parameter-matched only, architecture not matched; 2.463 epochs; n=3; GSM8K only), not headline `BPE_2K` 1.9024. The lowest observed CPython BPB is NRTF 0.3.0* 1.8010 under unmatched conditions, not a controlled win.

---

## 4. Publication-readiness checklist

| # | Criterion | Status | Evidence / gap |
|---:|---|---|---|
| 1 | Problem and contribution clearly framed as engineering + negative/methodological result | READY | Phase 6/7/8 reports + Phase 10 analyses |
| 2 | Exactness/reconstruction claims supported on full test splits | READY | 1,755/1,755 docs; 13/13 adversarial |
| 3 | Zero OOV caveated by fallback | READY WITH DISCLOSURE | Fig05, L-04 |
| 4 | Engineering improvements quantified and sourced | READY | Fig03/04/07, 376/376 plotted values validated |
| 5 | Negative BPB result stated honestly | READY | Fig02, BPB audit |
| 6 | Structural inflation diagnosed and controlled in reporting | READY | Fig09, descriptive `value_known_acc` with denominator caveat (not a fairness anchor), RemFig1 |
| 7 | Missing LM data labelled not invented | READY | NOT_MEASURED cells, provenance_type=NOT_MEASURED, Fig02/08 |
| 8 | NRTF non-canonical status everywhere | READY | All NRTF labels include governance status |
| 9 | Matched-parameter-budget/architecture causal comparison | **BLOCKED** | B-01; E3 matches total parameters only, architecture not matched; no new training authorized |
| 10 | Complete dataset LM coverage | **BLOCKED** | B-02; MBPP and P8 GSM8K missing |
| 11 | NRTF rights/identity clearance | **BLOCKED** | B-03; G14 PARTIAL |
| 12 | Same-harness BPE/BYTE baselines for LM and throughput | **BLOCKED** | B-05; P6 carried forward |
| 13 | BPB evaluation protocol disclosed | READY | 256-token chunks, first token of each chunk unscored, all raw bytes in denominator, excluded counts tabulated; metric relabelled BPB over scored tokens against raw test bytes; no rescoring |
| 14 | P7 RTF LM tokenizer-fit mismatch disclosed | READY | `split_subwords=False` vs `True`; vocab/token-count mismatch in CSV notes, reports, Fig10; no rescoring |
| 15 | Statistical inference (CIs, tests, power) | NOT READY | L-02; descriptive only |
| 16 | External replication / other hardware | NOT DONE | L-05 |
| 17 | Complete provenance in charts | READY | 1,097 chart checks, 10/10 PASS (665 evidence/derived = 606 value + 59 derived; 659 numeric + 6 boolean records); exact Fig02 warning; 376/376 plotted values match CSV |
| 18 | Complete provenance in tables | READY | 36/36 table checks, 28-row master & BPB CSVs |
| 19 | Historical artifacts untouched | READY | No edits outside Phase 10 dir |
| 20 | Reproducibility scripts and manifest | READY | Scripts, source CSVs and validation artifacts present; `PHASE10_MANIFEST.sha256` covers 62 files and was independently verified 2026-12-22: 0 missing, 0 extra, 0 SHA-256 mismatches (see `PHASE10_FINAL_DECISION.md` Section 6.4) |
| 21 | Independent external peer review | NOT DONE | Three internal critical reviewer passes with post-correction re-reviews and final governance verification only; all 28 findings/items `Corrected and verified`; no external journal review |
| 22 | Phase 9 authorization | NOT REQUESTED / NONE | Phase 8 closed; Phase 10 audit only |

Counts (22 criteria): 14 READY (some with mandatory disclosures), 4 BLOCKED on scientific scope, 1 NOT READY statistically, 2 NOT DONE external, 1 NOT REQUESTED/NONE (Phase 9 authorization).

---

## 5. Readiness by component

### 5.1 Charts and tables

- **Charts:** 10 new charts, 10/10 PASS, 300 DPI PNG + SVG + source CSV. Publication-grade for the bounded claims. Fig02 carries the required warning verbatim.
- **Comparison tables:** `PHASE10_MASTER_COMPARISON.csv` (28 rows, 10 arms) and `PHASE10_BPB_COMPARISON.csv` (28 rows; 14 MEASURED, 8 NOT_MEASURED, 6 NOT_COMPARABLE_LOSSY) pass 36/36 checks.
- **Existing charts:** numerically accurate but provenance-inconsistent; Phase 10 provides corrected charts while preserving originals. Any future publication should use Phase 10 charts or updated versions, not the old figures unedited.

### 5.2 Reproducibility

**Strengths:**

- Seed schedules documented.
- Determinism settings recorded in Phase 6/7/8.
- Protected inventory of 33,775 files.
- Independent OpenCode review in Phase 8 (`PASS_WITH_BOUNDED_LIMITATIONS`), three internal critical reviewer passes in Phase 10 (with post-correction re-reviews and final governance verification; all findings closed; no external peer review), and independent chart/table validators in Phase 10.
- Complete source CSVs, validation logs, reviewer record and SHA-256 manifest (62 entries; independently verified 2026-12-22 with 0 mismatches; see `PHASE10_FINAL_DECISION.md` Section 6.4).

**Weaknesses:**

- Single host; no cross-platform CI.
- No container lock or environment lockfile distributed with Phase 10 beyond the recorded Python/library versions.
- Phase 10 validators re-read raw evidence but did not rerun tokenizers or training (prohibited).
- No external replication.
- P8 test count 9 for Phase 8 suite (10 for P7; 19 aggregate) is historical; Phase 10 did not rerun pytest (package code untouched; not needed for audit).

### 5.3 Governance

- NRTF remains non-canonical; this is the foremost non-scientific blocker.
- RTF 0.4.0 is an engineering candidate; RTF 0.2.1 canonical remains untouched.
- No Phase 9 authorized; the research cycle is closed with documented limitations.

---

## 6. Conditions for the engineering/negative-result paper

If the team chooses to write the engineering/negative-result paper (the only currently viable paper), the minimum conditions are:

1. Title/abstract frame the contribution around lossless structural tokenization, exactness, remediation controls and negative BPB evidence, **not** tokenizer superiority.
2. Include the mandatory disclosures of Section 3 in abstract, methods and captions.
3. Present Fig02 with the warning inside the image and caption; never show BPB ranks without params/epochs/n.
4. Present Fig09/`value_known_acc` whenever RTF accuracy is discussed, labelled as a tokenization-dependent descriptive content-position accuracy with target counts/denominators (not a fairness anchor or ranking basis); never compare RTF overall accuracy directly with BPE/BYTE overall accuracy.
5. State that P6 BYTE/BPE are carried-forward references and that P8 measured CPython only.
6. State NRTF non-canonical status and the G14 partial gate; avoid presenting NRTF as a released tokenizer.
7. Include the single-host, pure-Python-vs-Rust, fallback and incomplete-coverage limitations.
8. Report the observed NRTF 0.3.0* CPython BPB as a hypothesis-generating observation requiring matched-budget follow-up, noting 1.42x BPE_2K parameters, fewer epochs (1.381 vs 1.619), P6 reference carry-forward, non-canonical status, and the scored-token BPB protocol.
9. Include the exact validation counts (1,097 chart checks; 36 table checks) and verified manifest reference.
10. Disclose the BPB evaluation protocol (256-token non-overlapping chunks, chunks <2 dropped, first token of each chunk never scored, context resets, all raw test bytes in denominator; 0.396%-0.607% tokens excluded across the 14 BPB-measured rows (up to 0.981% including lossy no-BPB arms); BPB over scored tokens against raw test bytes, not complete raw-stream likelihood; no rescoring) and the P7 RTF LM tokenizer-fit mismatch (`split_subwords=False` vs `True`; vocab 11,996/29,629 vs 12,002/21,706; scored 708,120/1,547,892 vs benchmark 711,514/1,466,002).
11. Describe E3 as a total-parameter-matched BPE control only (7,107,840 vs 7,092,736), architecture NOT matched (shared core 6,452,480 vs 3,225,088), and disclose E2's optimizer-step/warmup/schedule confound (1,104/484/701/421 steps; warmup 110/48/70/42).
12. Scope "lowest GSM8K BPB" correctly: E3 `BPE_2K_CAP_7M` 1.7898 is the lowest observed across all measured rows (unmatched architecture/exposure; GSM8K only), while BPE_2K 1.9024 is lowest among the 4 headline GSM8K cells.
13. Do not cite Phase 9 or future work as authorized; list the matched-budget experiment as future work requiring separate authorization.

If these conditions are met, the engineering/negative-result paper is **conditionally ready for internal review and external submission**.

---

## 7. Gap-closing roadmap (future, not authorized in Phase 10)

1. **Governance:** resolve NRTF identity/rights (B-03) or publish RTF+baselines only.
2. **Core experiment:** pre-register and run a joint matched-budget, equal-exposure, multi-seed LM comparison across BYTE, BPE, RTF exact, NRTF exact on all three datasets in one harness (B-01, B-02, B-05).
3. **Statistics:** pre-specify CIs, paired tests or equivalence margins, and seed count; report CIs not only SD.
4. **Implementation parity:** compare algorithms under comparable implementations or explicitly report both pure-Python and optimized paths.
5. **External replication:** Linux/other-hardware rerun of benchmark and exactness checks.
6. **Downstream utility:** if claiming practical value, evaluate generation/fine-tuning or task utility, not only BPB.

None of these were executed, authorized or simulated in Phase 10.

---

## 8. Publication readiness conclusion

> **Verdict:** `RESEARCH_EVIDENCE_READY_FOR_BOUNDED_ENGINEERING_AND_NEGATIVE_RESULT_DISSEMINATION_WITH_DISCLOSURES; NOT_READY_FOR_TOKENIZER_SUPERIORITY_OR_CANONICAL_NRTF_CLAIMS`.

The Phase 10 audit itself, the 10 validated charts, the 28-row comparison tables and the limitation register are suitable to support an engineering/negative-result manuscript and future hypothesis-driven work. They are not a licence for a superiority claim, a canonical NRTF claim, or a matched-budget causal conclusion. Publication is explicitly not authorized or performed by this audit.
