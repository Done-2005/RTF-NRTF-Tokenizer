# Changelog — relational-token-framework

## 0.2.0 (two-package split)

- **Split**: the tokenizer/representation/method/Copy-3 core is now
  this package alone; the public benchmark machinery ships as the
  independent `rtf-bench` distribution (user decisions U-NAME-A /
  U-NAME-B / U-DEP, 2026-11-15). The core tree is a byte-for-byte
  continuation of the adjudicated canonical source (`pkg/src/rtf`,
  2026-11-09 adjudication; 76/77 files verified byte-identical at the
  split, sole difference `_version.py`).
- **Version alignment**: `rtf.__version__` now mirrors this
  distribution's metadata (0.2.0), resolving the pre-existing 0.1.7
  (module) vs 0.1.8 (old combined metadata) mismatch (user decision
  U-VER).
- **Unicode policy frozen**: preserve exact input — no normalization
  anywhere in the tokenizer path; NFC/NFD remain distinct; exact
  reconstruction is byte-faithful at the atom level (user decision
  U-UNI; acceptance suite `test_acceptance_unicode.py`).
- **`get_or_register` documented** (commitment recorded in
  CANONICAL_SOURCE.md): find-or-create with `AUTO` origin and empty
  definition; README section added; behavior pinned by tests.
- **Acceptance suite added** (frozen D1 specification): exact
  reconstruction, Unicode, malformed/edge inputs, registries, typed
  atoms, serialization, guards — plus the copied regression backbone
  from the pkg test suite.
- **Documented behaviors pinned as findings** (no behavior change;
  flagged for future minor-release consideration):
  unknown language codes fall back deterministically to the
  `english` domain; non-dict tool specs render a degenerate
  `T:TOOL_CALL … <eos>` stream; empty/whitespace-only inputs yield
  the documented degenerate stream. None of these corrupt content or
  invent values.
- No Copy-3 architecture changes; no tokenizer rewrite.

## 0.1.8 (combined distribution; historical)

- Additive `rtf_bench` integration in the OLD combined distribution
  (the benchmark now lives in `rtf-bench`); core tree byte-parity
  guard; fixture data shipped (CC0-1.0); `BENCHMARK.md` binding scope
  doc. Core APIs unchanged from 0.1.7.

## 0.1.7 (canonical Copy-3 tokenizer generation)

- **CanonicalTokenizer**: the Copy-3-true DB-free tokenizer over the
  canonical typed-atom grammar
  `Q : T:ARITHMETIC N:10 R:TIMES N:5 E ASK ARITHMETIC` with shared
  punctuation and specials `[<pad>, <unk>, <sep>, <eos>]`;
  `fit()/fit_texts()`; definition/relation/procedural streams;
  serialize/deserialize; encode with UNK-guard; `make_pair` /
  `build_pairs` → EncodedPair (problem + `[SEP]` + answer + `[EOS]`,
  loss_start, solution-region slots); decode/decode_triples;
  `validate()` runs C05 schema guard (row length 6), C06 collision
  audit, C07 parameter parity; save/load.
- Per-kind permanent registries (TAG-/ROW-/COL-/CELL-) with JSON
  save/load, `audit_unique`, and the five diagnostic demos
  (case/slot/cell/value/meanings).

## 0.1.6 (portable [T,R,V] tokenizer campaign — five domains)

- **RTFTokenizer (kind='atoms')**: DB-free, content-preserving
  [T,R,V] tokenization over `python, java, math, tool, english`;
  `fit_texts()`, `encode_text()`, `encode_tool_call()`,
  `fit_tool_examples()`; vocab/token_to_id/id_to_token accessors;
  `validate()` guards V01–V05; `relationships()` /
  `cross_domain()` / `respond_relation()` delegating to the verified
  cross-domain graph (no invented edges); save/load as JSON.
- **Permanent registration**: `rtf.registration.Registration` — one
  global monotonic id space across TAG/ROW/VALUE/CELL, never
  restarted or reused, JSON save/load with the monotonic guard.
- Full reduced API and the four research kinds (`structured`,
  `combined`, `structural`, `char`) unchanged.
