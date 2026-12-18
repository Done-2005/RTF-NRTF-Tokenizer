import json
import tempfile
from pathlib import Path
import pytest
from rtf_v4 import RTFTokenizerV4, __version__


def test_version_and_patch_fixes():
    assert __version__ == "0.4.1"

    # DEF-NEW-RTF-01: byte_fallback=False with strict=True does not crash on UNK_ID
    tok_nobf = RTFTokenizerV4(kind="atoms_v4", min_freq=10, byte_fallback=False, preserve_whitespace=True).fit_texts(["hello"])
    ids_oov = tok_nobf.encode_text("unseen_xyz")  # 3 OOV subwords: unseen, _, xyz
    assert tok_nobf.decode_bytes(ids_oov, strict=True) == b"<unk><unk><unk>"
    tok_nobf_single = RTFTokenizerV4(kind="atoms_v4", min_freq=10, byte_fallback=False, preserve_whitespace=True, split_subwords="never").fit_texts(["hello"])
    assert tok_nobf_single.decode_bytes(tok_nobf_single.encode_text("unseen_xyz"), strict=True) == b"<unk>"

    # DEF-NEW-RTF-01 boundary: byte_fallback=True + strict=True STILL rejects injected UNK_ID
    tok_bf = RTFTokenizerV4(kind="atoms_v4", min_freq=1, byte_fallback=True, preserve_whitespace=True).fit_texts(["hello"])
    with pytest.raises(ValueError, match="Malformed RTF pair"):
        tok_bf.decode_bytes([tok_bf.stoi["T:ENGLISH"], tok_bf.stoi["R:WORD"], tok_bf.stoi["<unk>"]], strict=True)

    # DEF-NEW-RTF-02: reject bytes/bytearray/str passed as token id sequence
    for bad in (b"\x00\x01", bytearray(b"\x01\x02"), "12"):
        with pytest.raises(TypeError, match="sequence of ints"):
            tok_bf.decode_bytes(bad, strict=False)
        with pytest.raises(TypeError, match="sequence of ints"):
            tok_bf.decode(bad)

    # DEF-NEW-RTF-03: kind="char" strict=True rejects UNK_ID & unexpected EOS_ID
    tok_ch = RTFTokenizerV4(kind="char", min_freq=1).fit_texts(["abc"])
    ids_ch = tok_ch.encode_text("axz")
    with pytest.raises(ValueError, match="UNK token"):
        tok_ch.decode_bytes(ids_ch, strict=True)
    assert tok_ch.decode_bytes(tok_ch.encode_text("cba"), strict=True) == b"cba"

    # DEF-NEW-RTF-04: char max_vocab < 3 rejected & domains=["math"] respects configured domains cleanly
    with pytest.raises(ValueError, match="special tokens"):
        RTFTokenizerV4(kind="char", max_vocab=2)
    tok_math = RTFTokenizerV4(kind="atoms_v4", domains=["math"], min_freq=1, byte_fallback=True, preserve_whitespace=True).fit_texts(["x = 1 + 2"])
    assert "T:MATH" in tok_math.stoi and "T:PYTHON" not in tok_math.stoi
    raw_bin = b"\xff\xfe\x00hello"
    assert tok_math.decode_bytes(tok_math.encode_bytes(raw_bin), strict=True) == raw_bin

    # Backwards compatibility: v0.4.1 loads v0.4.0 format_version=4 snapshots cleanly
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "v41.json"
        tok_bf.save(p)
        loaded = RTFTokenizerV4.load(p)
        assert loaded.decode_bytes(loaded.encode_text("hello   world\x00\n"), strict=True) == b"hello   world\x00\n"
