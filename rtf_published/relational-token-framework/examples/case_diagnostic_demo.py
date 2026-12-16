"""Case diagnostic + RTF-CASE variant demo (additive to frozen canonical).

Two things this shows:

1. The VALUE-error diagnostic: given gold + model-predicted answer atoms,
   split VALUE errors into exact / case-only / different / missing and
   report the case-only fraction — the decision metric for whether the
   casing experiment is worth running.

2. The RTF-CASE arm: the exact same canonical streams, plus a V_CASE:
   atom before every V: VALUE (case as INFORMATION, never lossy), with a
   union-vocabulary Enc so the RTF-CASE model keeps identical parameter
   counts to BPE. The frozen CanonicalTokenizer is NOT modified.

Output is example/synthetic; the real deltas come from a trained model.
"""

from rtf.canonical import (
    CanonicalTokenizer, V_CASE, value_report, value_report_streams,
    summarize, with_case_meta, strip_case_meta, apply_case_meta_to_records,
    build_case_variant_pairs, case_summary,
)

SEP = "=" * 60

tok = CanonicalTokenizer().fit()

print(SEP)
print("1. BASELINE vs RTF-CASE STREAMS (exact VALUE preserved)")
print(SEP)
stream = tok.procedural_stream("ARITHMETIC", "arithmetic",
                               [("V:", "Print"), ("R:", "PLUS"), ("N:", "1")])
print("  baseline   :", " ".join(stream))
print("  RTF-CASE   :", " ".join(with_case_meta(stream)))
print("  strip-back :", " ".join(strip_case_meta(with_case_meta(stream))) ==
      " ".join(stream), "(round-trips to baseline)")

print(SEP)
print("2. V_CASE METADATA NEVER REPLACES THE VALUE")
print(SEP)
for raw in ["PRINT", "print", "Print", "printX", "10"]:
    s = with_case_meta(["Q", ":", "T:", "CODE", "E", "V:", raw, "ASK", "CODE"])
    meta = [t for t in s if t.startswith(V_CASE)]
    kept = [t for t in s if t == raw]
    print(f"  V:{raw:<7} -> {meta[0]:<14} keeps exact V:{kept[0]}")

print(SEP)
print("3. CASE-ERROR DIAGNOSTIC (synthetic predictions)")
print(SEP)
cases = [
    ("Print", ["Print", "a", "car"],  ["print", "a", "car"]),
    ("Car",   ["Print", "cat"],       ["print", "cat", "x"]),
    ("Exact", ["a", "b"],             ["a", "b"]),
    ("Miss",  ["a", "b", "c"],        ["a"]),
]
reports = [value_report(gold, pred) for _name, gold, pred in cases]
for name, gold, pred in cases:
    r = value_report(gold, pred)
    print(f"  {name:<5} gold={gold} pred={pred}")
    print(f"        exact={r['exact']} case_only={r['case_only']} "
          f"different={r['different']} missing={r['missing']}")
print("  aggregate:", summarize(reports))

print(SEP)
print("4. RTF-CASE PAIRS (union vocab, parameter-parity ready)")
print(SEP)
variant = apply_case_meta_to_records(tok.records)
pairs = build_case_variant_pairs(tok.records)
print(f"  records transformed : {len(variant)}")
print(f"  pair ids built      : {len(pairs)}")
print(f"  case atoms added    : {case_summary(tok.records)}")
syms = set()
for r in variant:
    syms.update(r["rtf_in"])
n_v_case = sum(1 for s in syms if s.startswith(V_CASE))
print(f"  V_CASE symbols in vocab : {n_v_case} "
      f"(e.g. {sorted(s for s in syms if s.startswith(V_CASE))[:4]})")

print(SEP)
print("5. FROZEN BASELINE VERIFICATION (untouched)")
print(SEP)
print(f"  baseline vocab has NO V_CASE atoms: "
      f"{not any(s.startswith(V_CASE) for s in tok.stoi)}")
print(f"  baseline streams unchanged: "
      f"{tok.serialize('what is 10 times 5 ?', 'ARITHMETIC', 'arithmetic')}")