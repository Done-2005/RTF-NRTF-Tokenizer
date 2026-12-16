from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

SEED = 20261203
N_EXAMPLES = 600
TRAIN_N = 480
VAL_N = 60
VERSION = "nrtf-phase8-synthetic-001"

ADJ = ["quick", "slow", "bright", "quiet", "dense", "sparse", "stable", "novel"]
NOUN = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "kappa", "omega", "sigma"]
UNICODE = ["café", "naïve", "世界", "Привет", "مرحبا", "😀"]
VERB = ["follows", "precedes", "likes", "avoids", "requires", "connects", "mentions", "transforms"]
RARE = ["rare907", "rare311", "rare524", "rare788", "rare142"]


def example(rng: random.Random, idx: int) -> str:
    a, b, c = rng.sample(NOUN, 3)
    adj1, adj2 = rng.sample(ADJ, 2)
    verb = rng.choice(VERB)
    num = rng.randint(0, 999)
    u = rng.choice(UNICODE)

    templates = [
        f"The {adj1} {a} {verb} the {adj2} {b}.",
        f"{a} and {b} {verb} {num} {c} tokens.",
        f"When {a} meets {b}, {c} {verb} {num}.",
        f"Q{num}: does {a} {verb} {b}? A: yes, {c} does.",
        f"Rule {num}: {adj1} {a} -> {adj2} {b} ({num}).",
        f"First {a} {verb} {b}; then {c} {verb} {num}; finally {u} follows {a}.",
        f"The {u} {a} {verb} {adj1} {b}, while {c} avoids {num}.",
        f"Sequence {num}: {a} {b} {c}; {adj1} {adj2}; {verb} {u}.",
    ]
    text = rng.choice(templates)
    if idx % 37 == 0:
        text += f" Note {rng.choice(RARE)} appears here."
    if idx % 53 == 0:
        text += f" Extra: {rng.choice(NOUN)} {rng.choice(NOUN)} {rng.randint(1000, 9999)}."
    return text


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    rng = random.Random(SEED)
    examples = []
    for i in range(N_EXAMPLES):
        text = example(rng, i)
        split = "train" if i < TRAIN_N else ("val" if i < TRAIN_N + VAL_N else "test")
        examples.append({"id": f"ex-{i:04d}", "split": split, "text": text})

    payload = {
        "version": VERSION,
        "seed": SEED,
        "generator": "evidence/phase8/scripts/prepare_dataset.py",
        "counts": {
            "total": len(examples),
            "train": TRAIN_N,
            "val": VAL_N,
            "test": N_EXAMPLES - TRAIN_N - VAL_N,
        },
        "examples": examples,
    }
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    payload["sha256"] = hashlib.sha256(canonical).hexdigest()

    out = root / "dataset" / "synthetic_dataset.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")

    summary = {
        "version": VERSION,
        "seed": SEED,
        "sha256": payload["sha256"],
        "counts": payload["counts"],
        "sample_records": examples[:5] + examples[TRAIN_N : TRAIN_N + 2] + examples[-2:],
        "path": str(out),
    }
    (root / "machine" / "dataset_spec.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
