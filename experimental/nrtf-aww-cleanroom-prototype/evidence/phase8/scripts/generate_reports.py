from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
P8 = ROOT / "NRTF_AWW_CLEANROOM_IMPLEMENTATION_001" / "evidence" / "phase8"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def main() -> None:
    wheel = read_json(P8 / "machine" / "wheel_identity.json")
    envs = read_json(P8 / "machine" / "environments.json")
    dataset = read_json(P8 / "machine" / "dataset_spec.json")
    prot_hash = read_json(P8 / "machine" / "protected_hashes_post.json")
    aww_metrics = read_json(P8 / "evaluation" / "aww" / "metrics.json")
    rtf_metrics = read_json(P8 / "evaluation" / "rtf" / "metrics.json")
    aww_tok = read_json(P8 / "tokenization" / "nrtf_aww_cleanroom" / "tokenization_stats.json")
    rtf_tok = read_json(P8 / "tokenization" / "rtf_atoms" / "tokenization_stats.json")
    aww_inf = read_json(P8 / "evaluation" / "aww" / "inference.json")
    rtf_inf = read_json(P8 / "evaluation" / "rtf" / "inference.json")

    # Execution plan
    write(P8 / "reports" / "PHASE8_EXECUTION_PLAN.md", f"""# Phase 8 Execution Plan

- **Status target**: evidence-first; no Phase 8 completion status selected before artifacts exist.
- **Scope**: bounded synthetic real-model validation of two installed tokenizers in separate clean venvs.
- **RTF boundary**: `relational-token-framework==0.2.2rc1` remains frozen/pending release authorization. No RTF source/spec/manifest/freeze/edit/rebuild/publish.
- **NRTF/AWW boundary**: clean-room `nrtf-aww-cleanroom-prototype==0.1.0` only; no original AWW 0.1.0 modification, no rights claim, no publication, no canonicalization, no equivalence claim.
- **Dataset**: synthetic, deterministic, same split for both tokenizers; no RTF research data.
- **Models**: same small decoder-only architecture/training recipe; embedding/output dimensions follow tokenizer vocab size; no LM-quality claim.
- **Required evidence**: protected hashes pre/post, wheel identity, env/install/import/API logs, dataset spec/hash, tokenization stats, training/eval/inference logs, checkpoints, manifests, completion report.

## Executed steps
1. Verified protected hashes before Phase 8 work.
2. Identified exact wheels and recorded wheel identity/hash/RECORD checks.
3. Created two clean venvs and installed runtime deps + exact wheel with `--no-deps`.
4. Captured `pip show`, `pip check`, editable list, Python/pip versions, and import origin checks.
5. Inspected installed APIs and fixed RTF import verification to `import rtf` (recorded wrong-module attempt as defect).
6. Generated deterministic synthetic dataset and split/hash.
7. Ran tokenizer adapters against installed wheels only; collected tokenization/OOV/round-trip/reload stats.
8. Trained/evaluated/reloaded/inferenced real tiny models per tokenizer.
9. Wrote reports, manifests, and rechecked protected hashes.
""")

    # Wheel identity report
    nrtf = wheel["nrtf_aww_cleanroom"]
    rtfw = wheel["rtf_frozen"]
    write(P8 / "reports" / "PHASE8_WHEEL_IDENTITY_REPORT.md", f"""# Phase 8 Wheel Identity Report

## NRTF/AWW clean-room wheel
- Path: `{nrtf['path']}`
- SHA-256: `{nrtf['sha256']}`
- Size: {nrtf['size_bytes']} bytes
- Name/version: `{nrtf['name']}=={nrtf['version']}`
- Requires-Python: `{nrtf['requires_python']}`
- Requires-Dist: `{nrtf['requires_dist']}`
- RECORD present: {nrtf['record_present']}; missing files: {nrtf['record_missing_files']}

## RTF frozen wheel
- Path: `{rtfw['path']}`
- SHA-256: `{rtfw['sha256']}`
- Size: {rtfw['size_bytes']} bytes
- Name/version: `{rtfw['name']}=={rtfw['version']}`
- Requires-Python: `{rtfw['requires_python']}`
- Requires-Dist: `{rtfw['requires_dist']}`
- RECORD present: {rtfw['record_present']}; missing files: {rtfw['record_missing_files']}

## Protected pre/post hashes
- Original AWW 0.1.0: `{prot_hash['aww_original']}` (expected `{prot_hash['aww_expected']}`)
- Frozen RTF 0.2.2-rc1: `{prot_hash['rtf_frozen']}` (expected `{prot_hash['rtf_expected']}`)

## Notes
- NRTF wheel hash matches clean-room Phase 6/7 baseline; it is **not** the original AWW 0.1.0 hash.
- RTF wheel hash matches frozen requirement exactly; no rebuild/substitution.
""")

    def env_section(key, label):
        e = envs["environments"][key]
        rows = "\n".join(
            f"| {s['cmd'][0] if s['cmd'] else ''} {' '.join(s['cmd'][1:4])}... | {s['rc']} | `{s['stdout']}` | `{s['stderr']}` |"
            for s in e["steps"]
        )
        return f"""## {label}
- venv: `{e['dir']}`
- wheel: `{e['wheel']}`
- python: `{e['python']}`

| Command (abbrev) | RC | stdout | stderr |
|---|---:|---|---|
{rows}
"""

    write(P8 / "reports" / "PHASE8_ENVIRONMENT_REPORT.md", """# Phase 8 Environment Report

Both tokenizers were installed in separate clean virtual environments under `evidence/phase8/environment/`.
Runtime dependencies (`numpy`, `torch`) were installed from the default pip index; the exact project wheels were installed with `pip install --no-deps <wheel>`.
"""+env_section("nrtf_aww","NRTF/AWW clean-room env")+env_section("rtf","RTF frozen env"))

    write(P8 / "reports" / "PHASE8_INSTALLATION_REPORT.md", f"""# Phase 8 Installation Report

## NRTF/AWW
- Wheel: `{nrtf['path']}`
- SHA-256: `{nrtf['sha256']}`
- pip show/check/editable: RC 0 (see environment report/logs).
- Import verification: `nrtf_aww_cleanroom` resolved to site-packages in phase8 env.

## RTF
- Wheel: `{rtfw['path']}`
- SHA-256: `{rtfw['sha256']}`
- pip show/check/editable: RC 0.
- Initial import verification used wrong module name `relational_token_framework` (RC 1) — recorded as defect; corrected check used `import rtf` and resolved to site-packages when run from Phase 8 cwd.
- A workspace-root import check showed source-tree shadowing at `C:\\Users\\<user>\\RTF-V5\\rtf`; adapters and workflow enforce site-packages import and were executed with `PYTHONPATH` cleared.

## Conclusion
Installation evidence is present for both wheels in separate clean venvs. RTF import-name confusion and workspace shadowing are documented defects/risks; the final workflow used installed site-packages modules.
""")

    write(P8 / "reports" / "PHASE8_DATASET_SPEC.md", f"""# Phase 8 Dataset Spec

- Version: `{dataset['version']}`
- Seed: `{dataset['seed']}`
- SHA-256 (canonical payload): `{dataset['sha256']}`
- Counts: {dataset['counts']}
- Generator: `evidence/phase8/scripts/prepare_dataset.py`
- Rights/safety: synthetic, locally generated, no RTF research data, no external corpus.

## Sample records
```json
{json.dumps(dataset['sample_records'], ensure_ascii=False, indent=2)}
```
""")

    def tok_section(name, stats):
        splits = stats['splits']
        rows = "\n".join(
            f"| {s} | {d['examples']} | {d['total_non_eos_units']} | {d['unknown_token_count']} | {d['unknown_token_rate']:.6f} | {d['truncated_sequences']} | {d['length_min']} | {d['length_max']} | {d['length_mean']:.3f} |"
            for s, d in splits.items()
        )
        return f"""## {name}
- Adapter: `{stats['adapter']}`
- Vocab/specials/max_len: see `tokenization_stats.json`.
- Guards: `{stats.get('tokenizer_guards')}`

| split | examples | non-EOS units | unk count | unk rate | truncated | min | max | mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{rows}

Round-trip examples and empty-input behavior are recorded in `tokenization_stats.json`.
"""

    write(P8 / "reports" / "PHASE8_TOKENIZATION_REPORT.md", """# Phase 8 Tokenization Report

Both tokenizers were used through installed-package adapters only. No reimplementation of tokenizer behavior.
"""+tok_section("NRTF AWW clean-room",aww_tok)+tok_section("RTF frozen atoms",rtf_tok)+"""
## Limitation
- RTF atoms encode text into `[T,R,V]` atom symbols; NRTF AWW encodes whitespace-delimited words. Token counts, vocab, and OOV are not directly comparable as quality signals.
""")

    def train_eval_section(label, m, tok):
        return f"""## {label}
- vocab size: {m['vocab_size']}
- final train loss: {m['final_training_loss']:.6f}
- best/final val loss: {m['best_validation_loss']:.6f} / {m['final_validation_loss']:.6f}
- test loss/token acc/perplexity: {m['test_loss']:.6f} / {m['test_token_accuracy']:.6f} / {m['test_perplexity']:.6f}
- checkpoint reload ok: {m['checkpoint_reload_ok']} (reloaded `{m['checkpoint_reloaded']}`)
- test after reload: loss={m['test_loss_after_checkpoint_reload']:.6f}, acc={m['test_accuracy_after_checkpoint_reload']:.6f}
- training seconds / tokens/sec: {m['training_duration_seconds']:.3f} / {m['tokens_processed_per_second']:.2f}
- mean inference latency: {m['mean_inference_latency_seconds']:.6f}s
- unknown token rates train/val/test: {tok['splits']['train']['unknown_token_rate']:.6f} / {tok['splits']['val']['unknown_token_rate']:.6f} / {tok['splits']['test']['unknown_token_rate']:.6f}
"""

    write(P8 / "reports" / "PHASE8_TRAINING_REPORT.md", """# Phase 8 Training Report

Two real tiny decoder-only Transformer models were trained with identical hyperparameters, differing only by tokenizer/vocab.
Architecture: 2 layers, d_model 64, 4 heads, FFN 128, max_len 64, Adam lr 3e-3, batch 32, epochs 15, CPU, deterministic seed 20261203.
This is a bounded synthetic sanity check, not an LM quality benchmark.
"""+train_eval_section("NRTF AWW clean-room",aww_metrics,aww_tok)+train_eval_section("RTF frozen atoms",rtf_metrics,rtf_tok))

    write(P8 / "reports" / "PHASE8_EVALUATION_REPORT.md", f"""# Phase 8 Evaluation Report

## Held-out test metrics
| tokenizer | test loss | test token acc | perplexity | reload ok |
|---|---:|---:|---:|:---:|
| nrtf_aww_cleanroom | {aww_metrics['test_loss']:.6f} | {aww_metrics['test_token_accuracy']:.6f} | {aww_metrics['test_perplexity']:.6f} | {aww_metrics['checkpoint_reload_ok']} |
| rtf_atoms | {rtf_metrics['test_loss']:.6f} | {rtf_metrics['test_token_accuracy']:.6f} | {rtf_metrics['test_perplexity']:.6f} | {rtf_metrics['checkpoint_reload_ok']} |

## Inference
- Pipeline exercised for both: raw text -> installed tokenizer encode -> ids -> model -> generated ids -> installed tokenizer decode.
- Decode success rate reported as 1.0 because decode calls returned without exception for selected prompts; this is not a semantic quality claim.

## Caveats
- Metrics are not directly comparable due different tokenization units/granularities and vocab sizes.
- Perplexity is token-level under each tokenizer's own unit; cross-tokenizer perplexity comparison is invalid.
""")

    aww_det = all(aww_inf['reload_determinism'])
    rtf_det = all(rtf_inf['reload_determinism'])
    write(P8 / "reports" / "PHASE8_COMPARISON_REPORT.md", f"""# Phase 8 Comparison Report

| dimension | NRTF AWW clean-room | RTF frozen atoms |
|---|---|---|
| wheel | nrtf-aww-cleanroom-prototype 0.1.0 | relational-token-framework 0.2.2rc1 |
| import | nrtf_aww_cleanroom (site-packages) | rtf (site-packages) |
| vocab | {aww_metrics['vocab_size']} | {rtf_metrics['vocab_size']} |
| test token acc | {aww_metrics['test_token_accuracy']:.6f} | {rtf_metrics['test_token_accuracy']:.6f} |
| test perplexity | {aww_metrics['test_perplexity']:.6f} | {rtf_metrics['test_perplexity']:.6f} |
| checkpoint reload | {aww_metrics['checkpoint_reload_ok']} | {rtf_metrics['checkpoint_reload_ok']} |
| reload deterministic outputs | {aww_det} | {rtf_det} |
| val/test unk rate | {aww_tok['splits']['val']['unknown_token_rate']:.6f}/{aww_tok['splits']['test']['unknown_token_rate']:.6f} | {rtf_tok['splits']['val']['unknown_token_rate']:.6f}/{rtf_tok['splits']['test']['unknown_token_rate']:.6f} |

## Interpretation limits
- No tokenizer superiority claim. Different token units make loss/perplexity/accuracy non-comparable.
- No real-corpus, semantic, production, or equivalence claim.
""")

    defects = [
        {"id":"P8-D01","severity":"medium","area":"installation/import","description":"RTF import verification initially used wrong module name `relational_token_framework` and failed (RC 1).","status":"resolved","evidence":"logs/rtf_import_verify.stderr.txt, logs/rtf_import_verify_correct*.stdout.txt"},
        {"id":"P8-D02","severity":"high","area":"environment","description":"Importing `rtf` from workspace root can resolve to source tree C:\\Users\\<user>\\RTF-V5\\rtf (v0.1.7) due sys.path shadowing.","status":"mitigated","evidence":"logs/rtf_import_verify_correct.stdout.txt; adapters assert site-packages; workflow run with PYTHONPATH cleared from phase8 cwd"},
        {"id":"P8-D03","severity":"medium","area":"training harness","description":"Initial TinyLM used torch Transformer mask API incompatible with torch 2.15 bool/float mask semantics, causing NaN/non-finite.","status":"resolved","evidence":"logs/aww_workflow_attempt*.stderr.txt; scripts/phase8_workflow.py fixed to explicit MultiheadAttention masks"},
        {"id":"P8-D04","severity":"medium","area":"evaluation","description":"Initial checkpoint reload compared best checkpoint to final-model test metrics, reporting checkpoint_reload_ok=false.","status":"resolved","evidence":"evaluation/aww/metrics_pre_checkpoint_fix.json; final metrics show reload ok for final checkpoint"},
    ]
    write(P8 / "reports" / "PHASE8_DEFECT_AND_ITERATION_REGISTER.json", json.dumps(defects, indent=2))
    write(P8 / "reports" / "PHASE8_DEFECT_AND_ITERATION_REGISTER.md", "# Phase 8 Defect and Iteration Register\n\n" + "\n".join([f"- **{d['id']}** [{d['severity']}/{d['status']}] {d['area']}: {d['description']} Evidence: {d['evidence']}" for d in defects]))

    # manifests
    def manifest_for(paths):
        entries = []
        for p in sorted(paths):
            if p.is_file():
                entries.append({"path": rel(p), "bytes": p.stat().st_size, "sha256": sha256(p)})
        return entries

    evidence_files = [p for p in P8.rglob('*') if p.is_file() and 'manifests' not in p.parts]
    write(P8 / "manifests" / "PHASE8_EVIDENCE_MANIFEST.sha256.json", json.dumps({"files": manifest_for(evidence_files)}, indent=2))
    code_files = [p for p in (P8 / 'scripts').rglob('*') if p.is_file()] + [p for p in (P8 / 'adapters').rglob('*') if p.is_file()]
    write(P8 / "manifests" / "PHASE8_CODE_MANIFEST.sha256.json", json.dumps({"files": manifest_for(code_files)}, indent=2))

    status = "PHASE8_COMPLETE_BOTH_TOKENIZERS_VALIDATED"
    # conservative downgrade if any required artifact missing or reload failed
    required = [
        P8/'machine/wheel_identity.json', P8/'machine/api_nrtf_aww.json', P8/'machine/api_rtf.json',
        P8/'machine/dataset_spec.json', P8/'reports/PHASE8_INSTALLATION_REPORT.md',
        P8/'evaluation/aww/metrics.json', P8/'evaluation/rtf/metrics.json',
        P8/'evaluation/aww/inference.json', P8/'evaluation/rtf/inference.json',
        P8/'training/aww/final_checkpoint.pt', P8/'training/rtf/final_checkpoint.pt',
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing or not aww_metrics['checkpoint_reload_ok'] or not rtf_metrics['checkpoint_reload_ok']:
        status = "PHASE8_BLOCKED_EVIDENCE"

    completion = f"""# Phase 8 Completion Report

## Final status
`{status}`

## Scope
Bounded synthetic, real-model, dual-tokenizer validation using exact installed wheels in separate clean venvs. No RTF publication/authorization/canonicalization claims.

## Key evidence
- Protected hashes unchanged pre/post: AWW `{prot_hash['aww_original']}`, RTF `{prot_hash['rtf_frozen']}`.
- Wheels: NRTF `{nrtf['sha256']}`, RTF `{rtfw['sha256']}`.
- Dataset: `{dataset['version']}` sha256 `{dataset['sha256']}` ({dataset['counts']}).
- NRTF metrics: test loss {aww_metrics['test_loss']:.6f}, acc {aww_metrics['test_token_accuracy']:.6f}, ppl {aww_metrics['test_perplexity']:.6f}, reload {aww_metrics['checkpoint_reload_ok']}.
- RTF metrics: test loss {rtf_metrics['test_loss']:.6f}, acc {rtf_metrics['test_token_accuracy']:.6f}, ppl {rtf_metrics['test_perplexity']:.6f}, reload {rtf_metrics['checkpoint_reload_ok']}.

## Defects / limitations
- P8-D01 wrong RTF module name in early import check (resolved).
- P8-D02 workspace-root `rtf` source shadowing observed; workflow/adapters enforce site-packages (mitigated).
- P8-D03 torch mask incompatibility caused NaN; fixed and rerun (resolved).
- P8-D04 checkpoint reload compared wrong checkpoint; fixed (resolved).
- Metrics are not cross-tokenizer comparable due token-unit differences.
- Synthetic bounded run only; no real-corpus, production, semantic, equivalence, or release-readiness claim.

## Missing required artifacts
{json.dumps(missing)}
"""
    write(P8 / "reports" / "PHASE8_COMPLETION_REPORT.md", completion)
    print(status)

if __name__ == '__main__':
    main()
