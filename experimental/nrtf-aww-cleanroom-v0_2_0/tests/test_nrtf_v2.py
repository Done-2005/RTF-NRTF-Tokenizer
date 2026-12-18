"""Independent unit, property, adversarial, serialization, and determinism tests for NRTF v0.2.0 (NON-CANONICAL)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1] / "packages/nrtf_v0_2_0/src"
sys.path.insert(0, str(PKG))

from nrtf_v2 import AwwCleanroomTokenizerV2, AwwTokenizerConfigV2, CANONICAL_STATUS, TokenizerError  # noqa: E402


CORPUS = [
    "def calc_sum(a_val, b_val):\n    return a_val + b_val\n",
    "Compute 3.14159 * 10**9 + 42 == 3141590042 -> True",
    "   leading spaces\tand tabs\r\n",
]


def test_non_canonical_identity_preserved():
    assert CANONICAL_STATUS == "NON_CANONICAL_INTERNAL_PROTOTYPE_0_2_0"


def test_zero_oov_and_exact_byte_roundtrip():
    tok = AwwCleanroomTokenizerV2(AwwTokenizerConfigV2(min_freq=1, max_vocab_size=4096)).fit(CORPUS)
    assert all(r["status"] == "PASS" for r in tok.validate())

    edge_cases = [
        "",
        "   \n\t  \r\n  ",
        "def unseenFunction_v9(x):\n    return x * α + β - √(π) # ∞",
        "punctuation: a(b), c[0]={1:2}; d.e/f\\g",
        "Literal markers collision: <pad> <unk> <eos> <0x41> <esc>:test",
        "NFD e\u0301 vs NFC \u00e9",
        "NBSP\xa0and bare\rCR\x0cFF",
        "Large repeats: " + ("hello_world(42)\n    " * 200),
    ]
    for s in edge_cases:
        ids = tok.encode(s)
        assert 1 not in ids  # zero UNK fallback
        dec = tok.decode(ids)
        assert dec == s


def test_batch_parity_and_min_freq_pruning():
    docs = [f"token_{i % 5} common_fn(arg_{i}) + {i}\n" for i in range(40)]
    tok = AwwCleanroomTokenizerV2(AwwTokenizerConfigV2(min_freq=2, max_vocab_size=512)).fit(docs)
    # Singletons like arg_17 shouldn't enter vocab (>300 overhead if unlimited), handled cleanly by <0x..>
    assert tok.vocab_size <= 512
    assert "arg_17" not in tok.token_to_id
    batch_ids = tok.encode_batch(docs[:10])
    assert batch_ids == [tok.encode(d) for d in docs[:10]]
    assert tok.decode_batch(batch_ids) == docs[:10]


def test_save_load_fresh_process_and_tamper():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "nrtf_v2.json"
        tok = AwwCleanroomTokenizerV2().fit(CORPUS)
        sample = "def unseen_v9():\n    return [1, 2, 3] # π\n"
        exp = tok.encode(sample)
        tok.save(p)

        code = (
            f"import sys, json; sys.path.insert(0, r'{PKG}'); "
            f"from nrtf_v2 import AwwCleanroomTokenizerV2; "
            f"t = AwwCleanroomTokenizerV2.load(r'{p}'); "
            f"ids = t.encode({sample!r}); "
            f"print(json.dumps({{'ids': ids, 'dec': t.decode(ids)}}))"
        )
        out = json.loads(subprocess.check_output([sys.executable, "-c", code], text=True))
        assert out["ids"] == exp
        assert out["dec"] == sample

        raw = json.loads(p.read_text(encoding="utf-8"))
        raw["vocab"]["inject"] = 99999
        p.write_text(json.dumps(raw), encoding="utf-8")
        with pytest.raises(TokenizerError, match="mismatch"):
            AwwCleanroomTokenizerV2.load(p)


def test_malformed_inputs_and_determinism():
    t1 = AwwCleanroomTokenizerV2().fit(CORPUS)
    t2 = AwwCleanroomTokenizerV2().fit(CORPUS)
    assert t1.token_to_id == t2.token_to_id
    with pytest.raises(TokenizerError):
        t1.encode(None)  # type: ignore
    with pytest.raises(TokenizerError):
        t1.decode([999999])
    with pytest.raises(TokenizerError):
        t1.decode([True])  # bool guard
    with pytest.raises(TokenizerError):
        AwwCleanroomTokenizerV2(AwwTokenizerConfigV2(mode="bad"))
