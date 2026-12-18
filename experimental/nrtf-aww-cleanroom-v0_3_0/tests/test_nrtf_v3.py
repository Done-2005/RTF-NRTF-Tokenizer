"""Phase 8 Comprehensive Test & Regression Suite for NRTF v0.3.0 (NON-CANONICAL)."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1] / "packages/nrtf_v0_3_0/src"
sys.path.insert(0, str(PKG))

from nrtf_v3 import AwwCleanroomTokenizerV3, AwwTokenizerConfigV3, CANONICAL_STATUS, TokenizerError  # noqa: E402

CORPUS = [
    "def calc_sum(a_val, b_val):\n    return a_val + b_val\n",
    "Compute 3.14159 * 10**9 + 42 == 3141590042 -> True",
    "   leading spaces\tand tabs\r\n",
]


def assert_byte_exact(tok: AwwCleanroomTokenizerV3, s: str) -> None:
    orig_bytes = s.encode("utf-8")
    ids = tok.encode(s)
    assert 1 not in ids  # zero UNK fallback
    rec_bytes = tok.decode_bytes(ids)
    rec_str = tok.decode(ids)
    assert orig_bytes == rec_bytes
    assert hashlib.sha256(orig_bytes).hexdigest() == hashlib.sha256(rec_bytes).hexdigest()
    assert rec_str == s


def test_non_canonical_status_and_byte_exact():
    assert CANONICAL_STATUS == "NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0"
    tok = AwwCleanroomTokenizerV3(AwwTokenizerConfigV3(min_freq=1, max_vocab_size=4096)).fit(CORPUS)
    assert all(r["status"] == "PASS" for r in tok.validate())

    samples = [
        "",
        "   \t\r\n\f\v\xa0   ",
        "                16_spaces\n        8_spaces\n",
        "def unseenFunction_v9(arg_alpha_beta):\n    return x * α + β - √(π) # ∞",
        "Markers collision: <pad> <unk> <eos> <0x41> <esc>:test <esc>:<0x42> <esc>:<esc>:deep",
        "NFC \u00e9 | NFD e\u0301 | Emoji 🚀",
        "NUL bytes \x00 middle \x00 end\x00",
        "Large: " + ("hello_world(42) == 42\n        return True\n" * 200),
    ]
    for s in samples:
        assert_byte_exact(tok, s)


def test_raw_bytes_surrogates_and_targeted_unk():
    tok = AwwCleanroomTokenizerV3(AwwTokenizerConfigV3(min_freq=1)).fit(CORPUS)
    raw = b"\x00\xff\xfehello_nrtf\x00\x80\x99"
    ids = tok.encode_bytes(raw)
    rec = tok.decode_bytes(ids)
    assert rec == raw
    assert hashlib.sha256(rec).hexdigest() == hashlib.sha256(raw).hexdigest()

    with pytest.raises(TokenizerError, match="surrogate"):
        tok.encode("bad_\ud800_str")

    # Targeted UNK handling: UNK under strict raises when skip_special=False; replace emits \ufffd strictly at UNK
    bad_ids = [tok._token_to_id["def"], 1, tok._token_to_id["return"]]
    with pytest.raises(TokenizerError, match="UNK"):
        tok.decode(bad_ids, skip_special=False, on_unk="strict")
    assert tok.decode(bad_ids, skip_special=False, on_unk="replace") == "def\ufffdreturn"


def test_oov_escaped_marker_and_partial_byte_vocab_rejection():
    tok = AwwCleanroomTokenizerV3(AwwTokenizerConfigV3(min_freq=2, max_vocab_size=512)).fit(["abc\ndef\n"] * 3)
    # OOV literal <0x41> and <esc>:x under min_freq=2 byte fallback
    assert_byte_exact(tok, "<0x41> <esc>:oov_payload <eos>")

    # Corrupt byte vocab completeness must be rejected
    bad_v = dict(tok._token_to_id)
    bad_v.pop("<0xff>")
    # Re-index contiguously
    rem = {t: i for i, (t, _) in enumerate(sorted(bad_v.items(), key=lambda kv: kv[1]))}
    with pytest.raises(TokenizerError, match="256"):
        tok._set_vocab(rem)


def test_persistence_fresh_process_and_guards():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "nrtf_v3.json"
        tok = AwwCleanroomTokenizerV3().fit(CORPUS)
        sample = "def unseen_v9():\n    return [1, 2, 3] # π\n"
        exp = tok.encode(sample)
        tok.save(p)
        raw = json.loads(p.read_text(encoding="utf-8"))
        assert "itos" in raw and "vocab" not in raw

        code = (
            f"import sys, json; sys.path.insert(0, r'{PKG}'); "
            f"from nrtf_v3 import AwwCleanroomTokenizerV3; "
            f"t = AwwCleanroomTokenizerV3.load(r'{p}'); "
            f"ids = t.encode({sample!r}); "
            f"print(json.dumps({{'ids': ids, 'dec': t.decode(ids)}}))"
        )
        out = json.loads(subprocess.check_output([sys.executable, "-c", code], text=True))
        assert out["ids"] == exp
        assert out["dec"] == sample

        raw["itos"].append("inject")
        p.write_text(json.dumps(raw), encoding="utf-8")
        with pytest.raises(TokenizerError, match="mismatch"):
            AwwCleanroomTokenizerV3.load(p)

    with pytest.raises(TokenizerError):
        tok.encode(None)  # type: ignore
    with pytest.raises(TokenizerError):
        tok.decode([True])
    with pytest.raises(TokenizerError):
        tok.decode([999999])
