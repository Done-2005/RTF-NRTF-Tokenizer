# Phase 8 Execution Plan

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
