"""CanonicalTokenizer demo (0.1.7) - the Copy-3-true tokenizer.

Shows the canonical typed-atom stream, Enc union vocabulary (WITH <sep>),
EncodedPair loss-start/slots, the three permanent safety checks, per-kind
registration, cross-domain verdicts and persistence. Run from NEUTRAL dir:

    python canonical_demo.py
"""

from rtf.canonical import CanonicalTokenizer

SEP = "=" * 60
tok = CanonicalTokenizer().fit()

print(SEP)
print("1. CANONICAL TYPED-ATOM STREAMS (Copy-3 grammar)")
print(SEP)
for stream, label in [
    (tok.definition_stream("PYTHON"), "definition: what is PYTHON ?"),
    (tok.relation_stream("PYTHON", "USED_FOR", "STATISTICS"),
     "relation: PYTHON used for STATISTICS ?"),
    (tok.procedural_stream("ARITHMETIC", "arithmetic",
                           [("N:", "10"), ("R:", "TIMES"), ("N:", "5")]),
     "procedural: what is 10 times 5 ?"),
]:
    print(f"  {label}\n    {' '.join(stream)}")

print(SEP)
print("2. ENCODED PAIR (problem + SEP + answer + EOS)")
print(SEP)
pair = tok.make_pair(tok.definition_stream("PYTHON"),
                     tok.definition_answer_stream("PYTHON"),
                     pair_id="DEF_PYTHON")
print(f"  ids        : {pair.ids}")
print(f"  loss_start : {pair.loss_start}  (predict ids[t] for t >= {pair.loss_start})")
print(f"  slots      : {pair.slots}")

print(SEP)
print("3. PERMANENT SAFETY CHECKS")
print(SEP)
for f in tok.validate():
    status = "PASS" if f["status"] == "PASS" else "FAIL  <--"
    print(f"  {f['code']} {status}  {f['detail']}")

print(SEP)
print("4. PERMANENT PER-KIND REGISTRY (identity layer)")
print(SEP)
from rtf.canonical import ROWS, TAGS_REGISTRY, COLS, CELLS, register_col, register_cell
meaning = register_col("meaning")
rel_col = register_col("relationship")
t_py = TAGS_REGISTRY.register("PYTHON", domain="PYTHON")
t_st = TAGS_REGISTRY.register("STATISTICS", domain="STATISTICS")
r_py = ROWS.register("DEF_PYTHON", domain="PYTHON", category="definition")
cell = register_cell(r_py, meaning, "the python programming language")
print(f"  TAG  : {TAGS_REGISTRY.label(t_py)} -> PYTHON      "
      f"{TAGS_REGISTRY.label(t_st)} -> STATISTICS")
print(f"  ROW  : {ROWS.label(r_py)} -> DEF_PYTHON")
print(f"  CELL : {CELLS.label(cell)} = {ROWS.label(r_py)} / {COLS.label(meaning)}")

print(SEP)
print("5. CROSS-DOMAIN (verified function)")
print(SEP)
v = tok.cross_domain("PYTHON", "USED_FOR", "STATISTICS")
print(f"  PYTHON USED_FOR STATISTICS -> {v.state} / {v.confidence} / {v.action}")
print(f"  respond: {' '.join(tok.respond_relation('PYTHON', 'USED_FOR', 'STATISTICS'))}")

print(SEP)
print("6. RAW TEXT -> CONTENT-PRESERVING STREAM (fit_texts mode)")
print(SEP)
texts = ["def f(x):\n    return x + 1", "2 + 3 = 5",
         "the cat sat on the mat"]
langs = ["python", "math", "english"]
tt = CanonicalTokenizer().fit_texts(texts, languages=langs)
print(f"  text vocab: {tt.vocab_size} symbols "
      f"(all OOV values preserved as typed atoms, no UNK)")
for i, text in enumerate(texts):
    ids = tt.encode_text(text, language=langs[i])
    print(f"  [{langs[i]}] {' '.join(tt.decode(ids))}")
del tt

print(SEP)
print("7. PERSISTENCE")
print(SEP)
import json, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    path = str(Path(tmp) / "canonical.json")
    tok.save(path)
    meta = json.loads(Path(path).read_text(encoding="utf-8"))
    print(f"  saved {path}  kind={meta['kind']} vocab={len(meta['itos'])} "
          f"records={len(meta['records'])}")
    tok2 = CanonicalTokenizer.load(path)
    same = tok2.encode(tok.definition_stream("PYTHON")) == \
        tok.encode(tok.definition_stream("PYTHON"))
    print(f"  reload encode identical: {same}")