"""Independent unit, property, adversarial, serialization, and determinism tests for RTF v0.3.0."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1] / "packages/rtf_v0_3_0/src"
sys.path.insert(0, str(PKG))

from rtf_v3 import RTFTokenizerV3  # noqa: E402


CORPUS = [
    "def calc_sum(a_val, b_val):\n    return a_val + b_val\n",
    "Compute 3.14159 * 10**9 + 42 == 3141590042 -> True",
    {"function": "get_weather", "arguments": {"city": "Chennai", "units": "metric"}},
    "Let alpha + beta = gamma; x := y // 2 + (z << 1).",
]


def test_rtf_ser_01_char_mode_save_load_fixed():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "rtf_char.json"
        t = RTFTokenizerV3(kind="char").fit_texts(["abc123\nxyz"])
        ids1 = t.encode_text("abc\nxyz")
        t.save(p)
        t2 = RTFTokenizerV3.load(p)
        ids2 = t2.encode_text("abc\nxyz")
        assert ids1 == ids2
        assert t2.decode_source(ids2) == "abc\nxyz"


def test_atoms_v3_zero_oov_and_byte_exact_roundtrip():
    t = RTFTokenizerV3(kind="atoms_v3", min_freq=1, byte_fallback=True, preserve_whitespace=True, split_subwords=True)
    t.fit_texts(CORPUS)
    assert all(r["status"] == "PASS" for r in t.validate())

    samples = [
        "def never_seen_func(myUnseenCamelVar_v9):\n    if myUnseenCamelVar_v9 >= 0:\n        return myUnseenCamelVar_v9 ** 2\n",
        "Unicode math: α + β = π, Δ ≥ 0, √x ≠ ∞ 🚀",
        "    \n\t  \r\n   exact spaces!  ",
        "",
        "0xdead_beef + 1e-5 := total_count",
        "def WS_123(WS_abc):\n    return WS_123",
        "BUILD_GNU_TYPE = _priv_UPPER_2(get_config_var)",
    ]
    for s in samples:
        ids = t.encode_text(s)
        assert t.stoi["<unk>"] not in ids
        assert t.decode_source(ids) == s


def test_atoms_v3_structured_no_ws_mode():
    t = RTFTokenizerV3(kind="atoms_v3", min_freq=2, byte_fallback=True, preserve_whitespace=False)
    t.fit_texts(CORPUS * 2)
    ids = t.encode_text("def brand_new(x): return x + 1")
    assert t.stoi["<unk>"] not in ids
    # Pure [T,R,V] symbols preserved cleanly
    syms = t.decode(ids)
    assert syms[0].startswith("T:")
    assert all(sym.startswith(("T:", "R:", "V:")) or sym in ("<pad>", "<unk>", "<eos>") for sym in syms)


def test_save_load_tamper_and_fresh_process():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "rtf_v3.json"
        t = RTFTokenizerV3(kind="atoms_v3").fit_texts(CORPUS * 2)
        sample = "def calc_sum(z):\n    return z := 0x10 + 1"
        expected = t.encode_text(sample)
        t.save(p)

        # Fresh-process load + encode parity
        code = (
            f"import sys, json; sys.path.insert(0, r'{PKG}'); "
            f"from rtf_v3 import RTFTokenizerV3; "
            f"tok = RTFTokenizerV3.load(r'{p}'); "
            f"ids = tok.encode_text({sample!r}); "
            f"print(json.dumps({{'ids': ids, 'rt': tok.decode_source(ids)}}))"
        )
        out = json.loads(subprocess.check_output([sys.executable, "-c", code], text=True))
        assert out["ids"] == expected
        assert out["rt"] == sample

        # SHA-256 tamper rejection
        raw = json.loads(p.read_text(encoding="utf-8"))
        raw["sha256"] = "0" * 64
        p.write_text(json.dumps(raw), encoding="utf-8")
        with pytest.raises(ValueError, match="SHA-256"):
            RTFTokenizerV3.load(p)


def test_determinism_and_malformed_inputs():
    t1 = RTFTokenizerV3(kind="atoms_v3").fit_texts(CORPUS * 2)
    t2 = RTFTokenizerV3(kind="atoms_v3").fit_texts(CORPUS * 2)
    assert t1.itos == t2.itos
    assert t1.encode_batch(CORPUS) == t2.encode_batch(CORPUS)
    with pytest.raises(TypeError):
        RTFTokenizerV3(kind="atoms_v3").fit_texts([12345])
    with pytest.raises(ValueError):
        RTFTokenizerV3(kind="atoms_v3").encode_text("not fitted")
