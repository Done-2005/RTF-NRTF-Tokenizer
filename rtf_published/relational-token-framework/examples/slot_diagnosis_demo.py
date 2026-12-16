"""Slot-level T/R/V diagnosis demo.

Measures TAG / ROW / VALUE *separately* on the same gold pairs, with
chance baselines (1/N_T, 1/N_R, 1/N_V), top-5, per-slot CE, and the
gain-over-chance for each slot — using a frozen model's predictions
without any tokenizer/vocab/architecture change.

The demo runs three scenarios:
    A. Oracle replay        (the trained model decodes perfectly)
    B. Weak-VALUE model     (T/R strong, VALUE likes a wrong number)
    C. Random VALUE guesser (VALUE at chance)
"""

from rtf.canonical import DEFS, PROCEDURAL, RELATIONS, build_encoder, \
    build_records, make_pair
from rtf.canonical.slot_diag import (TAG, VALUE, canonical_slots,
                                     format_three_way, slot_report_on_pairs)


def main():
    records = build_records(DEFS, RELATIONS, PROCEDURAL)
    enc = build_encoder(records, None)
    pairs = [make_pair(enc, r["rtf_in"], r["rtf_out"],
                       pair_id=r["id"], solution_domain=r["domain"])
             for r in records]

    def task_of(pair):
        cat = pair.pair_id.split("_")[0]
        return {"DEF": "definition", "REL": "relation",
                "PROC": "arithmetic"}[cat]

    oracle = [list(p.ids) for p in pairs]

    wrong_num = next(r["rtf_out"][0] for r in records
                     if r["category"] == "arithmetic" and r["rtf_out"]
                     and r["rtf_out"][0] != "4")
    weak = []
    for pair in pairs:
        ids = list(pair.ids)
        atoms = [enc.itos[i] for i in ids[pair.loss_start - 1:]]
        for j in range(len(atoms)):
            pos = pair.loss_start - 1 + j
            slots = canonical_slots(task_of(pair), len(atoms))
            if slots[j] == VALUE and pair.pair_id.startswith("PROC"):
                ids[pos] = enc.stoi[wrong_num] if atoms[j] != wrong_num \
                    else enc.stoi["4"]
        weak.append(ids)

    random = []
    for pair in pairs:
        ids = list(pair.ids)
        rnd = "4"
        for j in range(len(ids)):
            if pair.loss_start - 1 <= j < len(ids) - 1:
                ids[j] = enc.stoi[rnd]
        random.append(ids)

    print("=" * 66)
    print("SLOT-LEVEL T/R/V DIAGNOSIS (frozen checkpoint evaluation)")
    print("=" * 66)
    for name, preds in (("A. ORACLE REPLAY", oracle),
                        ("B. WEAK-VALUE MODEL", weak),
                        ("C. RANDOM VALUE GUESSER", random)):
        r = slot_report_on_pairs(pairs, preds, enc, task_of=task_of)
        print(f"\n{name}")
        print(format_three_way(r))
        print("   chance baselines :", r["chance_baselines"])


if __name__ == "__main__":
    main()