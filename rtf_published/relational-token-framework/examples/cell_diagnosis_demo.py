"""CELL-address diagnostic demo.

Shows how the TAG+ROW -> CELL -> VALUE pipeline would be MEASURED on a
frozen checkpoint (no timing, no variant training). The diagnostic asks:

    1. TAG + ROW -> CELL    selection accuracy (vs chance 1/N_CELL)
    2. CELL -> VALUE        retrieval accuracy (vs chance 1/values_per_cell)
    3. TAG + ROW -> VALUE   direct prediction accuracy (vs chance 1/N_VALUE)

and then applies the decision rule: if selection and retrieval are both
strong but direct is weak -> the single-shot pathway is the bottleneck.
"""

from rtf.canonical.cell_diag import (LookupMetrics, arm_streams, cell_id_for,
                                     format_lookup, verdict)


def main():
    print("=" * 64)
    print("CELL-SELECTION DIAGNOSTIC (frozen checkpoint measurement)")
    print("=" * 64)

    print("\n1. THE EXCEL ANALOGY (three representations)")
    tag, row, value = "PYTHON", "MEANING", "the language"
    cell = cell_id_for(tag, row)
    print("   Arm A baseline :", " ".join(arm_streams(tag, row, value, arm="A")))
    print("   Arm B +CELL    :", " ".join(
        arm_streams(tag, row, value, cell, arm="B")))
    print("   Arm C CELL-first:", " ".join(
        arm_streams(tag, row, value, cell, arm="C")))
    print("   cell address   :", cell, "(deterministic, NO arithmetic on ids)")
    print("   excel view     :  A(column) x 1(row) -> \"the language\" "
          "-> formula =A1+0 (cell derivation)")

    print("\n2. THE THREE HYPOTHESIS PATTERNS (what each verdict means)")
    scenarios = [
        ("PATHWAY bottleneck  (model has the value, single-shot is weak)",
         LookupMetrics(100, 98, 95, 100, 47, 10, 50, 2)),
        ("CELL-ADDRESSING bottleneck (cannot pick the right cell)",
         LookupMetrics(100, 50, 95, 100, 47, 10, 50, 2)),
        ("DEEPER representation bottleneck",
         LookupMetrics(100, 50, 40, 100, 30, 10, 50, 2)),
        ("ALIGNED  (no clear single gap)",
         LookupMetrics(100, 97, 96, 100, 94, 10, 50, 2)),
    ]
    for name, lm in scenarios:
        print(f"\n   {name}")
        print("   " + format_lookup(lm).replace("\n", "\n   "))

    print("\n3. VERDICT KEYS (input to the decision about a CELL variant)")
    for name, lm in scenarios[1:3]:
        print(f"   {verdict(lm)}")
    print("\n   IMPORTANT: measuring a bottleneck does NOT mean a CELL arm")
    print("   will win; it only tells you WHICH component to test next,")
    print("   and it does NOT touch the canonical baseline/tokenizer.")


if __name__ == "__main__":
    main()