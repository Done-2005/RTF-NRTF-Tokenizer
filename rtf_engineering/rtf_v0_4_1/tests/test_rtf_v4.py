"""Phase 8 Comprehensive Test & Regression Suite for RTF v0.4.0."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1] / "packages/rtf_v0_4_0/src"
sys.path.insert(0, str(PKG))

from rtf_v4 import RTFTokenizerV4  # noqa: E402

CORPUS = [
    "def calc_sum(a_val, b_val):\n    return a_val + b_val\n",
    "Compute 3.14159 * 10**9 + 42 == 3141590042 -> True",
    {"function": "get_weather", "arguments": {"city": "Chennai", "units": "metric"}},
    "Let alpha + beta = gamma; x := y // 2 + (z << 1).",
] * 2


def assert_byte_exact(tok: RTFTokenizerV4, s: str) -> None:
    orig_bytes = s.encode("utf-8")
    ids = tok.encode_text(s)
    assert tok.stoi["<unk>"] not in ids
    rec_bytes = tok.decode_bytes(ids, strict=True)
    rec_str = tok.decode_source(ids, strict=True)
    assert orig_bytes == rec_bytes
    assert hashlib.sha256(orig_bytes).hexdigest() == hashlib.sha256(rec_bytes).hexdigest()
    assert rec_str == s


def test_byte_exact_and_collision_edges():
    tok = RTFTokenizerV4(kind="atoms_v4", min_freq=2, byte_fallback=True, preserve_whitespace=True, split_subwords="fallback")
    tok.fit_texts(CORPUS + ["def WS_0a(B_41): return WS_0a", "WS_0a B_41 WS_20"])
    assert all(f["status"] == "PASS" for f in tok.validate())

    samples = [
        "",
        "   \t\r\n\f\v\xa0   trailing_ws   \n",
        "                16 spaces\n            12 spaces\n        8 spaces\n",
        "def WS_0a(B_41):\n    val := WS_20 + B_ff # literal token collision test!\n",
        "def unseenCamelVar_v9(arg_alpha_beta):\n    msg = \"unseen_literal_hello_world := 42!\"\n    return msg\n",
        "NFC \u00e9 | NFD e\u0301 | Greek α+β=π | Emoji 🚀🔬",
        "Literal NUL char: abc\x00def\x00ghi",
        "0xdead_beef + 0b1010 + 0o755 + 1.5e-8",
    ]
    for s in samples:
        assert_byte_exact(tok, s)


def test_raw_bytes_and_lone_surrogate_policy():
    tok = RTFTokenizerV4(kind="atoms_v4", min_freq=1).fit_texts(CORPUS)
    # Valid + invalid UTF-8 bytes including NUL \x00
    raw = b"\x00\xff\xfehello_rtf\x00\x80\x81\x99"
    ids = tok.encode_bytes(raw)
    rec = tok.decode_bytes(ids, strict=True)
    assert rec == raw
    assert hashlib.sha256(rec).hexdigest() == hashlib.sha256(raw).hexdigest()

    # Lone surrogate in str raises explicit ValueError rather than cryptic codec failure later
    with pytest.raises(ValueError, match="surrogate"):
        tok.encode_text("bad_\ud800_text")


def test_max_vocab_hard_cap_and_subword_policies():
    # Strict max_vocab cap must never be exceeded
    tok = RTFTokenizerV4(kind="atoms_v4", min_freq=1, max_vocab=340, split_subwords="always").fit_texts(CORPUS)
    assert tok.vocab_size <= 340
    assert all(f["status"] == "PASS" for f in tok.validate())
    assert_byte_exact(tok, "def camelCaseFn(a_b_c): return a_b_c + 1")

    with pytest.raises(ValueError):
        RTFTokenizerV4(kind="atoms_v4", max_vocab=50).fit_texts(CORPUS)


def test_strict_stream_validation_and_char_ser_01():
    tok = RTFTokenizerV4(kind="atoms_v4").fit_texts(CORPUS)
    ids = tok.encode_text("def f(): return 1")
    # Truncate trailing token (before EOS) so odd R/V count remains
    odd_ids = ids[:-2] + [ids[-1]]
    with pytest.raises(ValueError, match="odd"):
        tok.decode_bytes(odd_ids, strict=True)
    with pytest.raises(TypeError):
        tok.decode_bytes([True])  # bool guard

    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "char.json"
        tc = RTFTokenizerV4(kind="char").fit_texts(["abc123\nxyz"])
        tc.save(cp)
        tc2 = RTFTokenizerV4.load(cp)
        assert tc2.decode_source(tc2.encode_text("abc\nxyz")) == "abc\nxyz"

        vp = Path(td) / "v4.json"
        tok.save(vp)
        raw = json.loads(vp.read_text(encoding="utf-8"))
        # Also verify compact disk size (no duplicate stoi in v4 snapshot)
        assert "stoi" not in raw
        code = (
            f"import sys, json; sys.path.insert(0, r'{PKG}'); "
            f"from rtf_v4 import RTFTokenizerV4; t = RTFTokenizerV4.load(r'{vp}'); "
            f"s = 'def calc_sum(x):\\n    return x'; ids = t.encode_text(s); "
            f"print(json.dumps({{'ids': ids, 'rt': t.decode_source(ids, strict=True)}}))"
        )
        out = json.loads(subprocess.check_output([sys.executable, "-c", code], text=True))
        assert out["rt"] == "def calc_sum(x):\n    return x"

        raw["sha256"] = "0" * 64
        vp.write_text(json.dumps(raw), encoding="utf-8")
        with pytest.raises(ValueError, match="SHA-256"):
            RTFTokenizerV4.load(vp)


def test_trv_symbol_invariant_on_struct_mode():
    t = RTFTokenizerV4(kind="atoms_v4", min_freq=2, preserve_whitespace=False).fit_texts(CORPUS)
    syms = t.decode(t.encode_text("def brand_new(x):\r\n    return x + 1"))
    assert all(s.startswith(("T:", "R:", "V:")) or s == "<eos>" for s in syms)
