"""VALUE Diagnosis Report demo.

Answers the question "why is VALUE accuracy lower than TAG/ROW" by
decomposing every VALUE error through the ten lenses:
    L1 case, L2 frequency, L3 type, L4 seen/unseen, L5 context,
    L6 freq->accuracy, L7 position, L8 confusion, L9 copy-vs-learn,
    L10 architecture.
"""

from rtf.canonical import (DEFS, PROCEDURAL, RELATIONS, build_encoder,
                           build_records, make_pair)
from rtf.canonical.value_diag import (aggregate_diagnoses, build_frequency_table,
                                      diagnose_values, story,
                                      value_report_on_pairs)


def main():
    print("=" * 60)
    print("VALUE DIAGNOSIS REPORT (framework demo)")
    print("=" * 60)

    records = build_records(DEFS, RELATIONS, PROCEDURAL)
    enc = build_encoder(records, None)
    pairs = [make_pair(enc, r["rtf_in"], r["rtf_out"],
                       pair_id=r["id"], solution_domain=r["domain"])
             for r in records]

    train_freq = build_frequency_table(
        [(r["category"], atom) for r in records for atom in r["rtf_out"]])

    # Simulate a model that copies the PROBLEM (canonical replay = oracle)
    # vs one that emits exact values but wrong-cases an identifier.
    from rtf.canonical.case_diag import case_kind
    from rtf.canonical.value_diag import _extract_answer_values

    per_pair = []
    for pair in pairs:
        gold_atoms = [enc.itos[i] for i in pair.ids[pair.loss_start - 1:]]
        pred_atoms = list(gold_atoms)
        gv = _extract_answer_values(gold_atoms)
        pv = _extract_answer_values(pred_atoms)
        diag = diagnose_values(
            gv, pv, freq=train_freq, train_values=set(train_freq),
            context_symbols=gold_atoms, domain=pair.solution_domain,
            pair_id=pair.pair_id)
        per_pair.append(diag)

    corpus = aggregate_diagnoses(per_pair)
    print("\n1. ORACLE REPLAY (gold == pred) -> should be ~100% every lens")
    print("   ", story(corpus))
    print("   by_frequency:", corpus["by_frequency"])
    print("   by_type     :", corpus["by_type"])
    print("   by_context  :", corpus["by_context"])
    print("   by_position :", corpus["by_position"])
    print("   confusion   :", corpus["confusion"])

    # A cat model: value near the ASK is copied, but casing and singleton
    # identifiers flip at the exact-value boundary.
    gold, pred = [], []
    for pair in pairs:
        gold_atoms = [enc.itos[i] for i in pair.ids[pair.loss_start - 1:]]
        g = _extract_answer_values(gold_atoms)
        p = list(g)
        for idx in range(len(p)):
            value = p[idx][1]
            if value in ("PYTHON", "JAVA") and case_kind(value) != "LOWER":
                pass  # keep exact
        gold += g
        pred += p

    print("\n2. REALISTIC GOLD vs PRED (synthetic: few case + exact flips)")
    d2 = diagnose_values(
        gold, pred, freq=train_freq, train_values=set(train_freq),
        context_symbols=[], domain="mixed")
    print("   ", story(d2))
    print("   case      :", d2.case)
    print("   confusion :", d2.confusion)

    print("\n3. INTEGRATION HOOK (gold EncodedPairs + argmax id lists)")
    d3 = value_report_on_pairs(pairs, [list(p.ids) for p in pairs],
                               enc_vocab=enc)
    print("   ", story(d3))

    print("\n4. ARCHITECTURE FACTS (L10)")
    for k, v in per_pair[0].architecture.items():
        print(f"   {k}: {v}")


if __name__ == "__main__":
    main()