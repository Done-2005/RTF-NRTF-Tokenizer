import hashlib
import tempfile
from pathlib import Path
import pytest
from nrtf_v3 import AwwCleanroomTokenizerV3, AwwTokenizerConfigV3, CANONICAL_STATUS, TokenizerError, __version__


def test_version_and_non_canonical_status():
    assert __version__ == "0.3.1"
    assert CANONICAL_STATUS == "NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1"


def test_min_vocab_boundary_259_to_279():
    corpus = ["def f(x):\n    return x + 1\n", "    indented   line\t\r\n"]
    sample = "def g(y):\n    return y * 2\x00\n"
    for mv in (259, 260, 270, 279, 280):
        tok = AwwCleanroomTokenizerV3(AwwTokenizerConfigV3(min_freq=1, max_vocab_size=mv)).fit(corpus)
        assert tok.vocab_size == mv
        assert all(f["status"] == "PASS" for f in tok.validate())
        rec = tok.decode_bytes(tok.encode(sample))
        assert rec == sample.encode("utf-8")
        assert hashlib.sha256(rec).hexdigest() == hashlib.sha256(sample.encode("utf-8")).hexdigest()


def test_corrupt_hex_token_and_bytearray_and_legacy_on_unk():
    tok = AwwCleanroomTokenizerV3(AwwTokenizerConfigV3(min_freq=1, max_vocab_size=512)).fit(["hello"])
    with pytest.raises(TokenizerError, match="ids must be a sequence"):
        tok.decode_bytes(bytearray(b"\x01\x02"))
    with pytest.raises(TokenizerError, match="invalid hex byte token"):
        tok._set_vocab({"<pad>": 0, "<unk>": 1, "<eos>": 2, "<0xzz>": 3, **{f"<0x{b:02x}>": b + 4 for b in range(256)}})

    tok_leg = AwwCleanroomTokenizerV3(AwwTokenizerConfigV3(mode="legacy_ws_nfc", min_freq=1, max_vocab_size=512, unknown_policy="unk")).fit(["hello"])
    ids = tok_leg.encode("unseen")
    with pytest.raises(TokenizerError, match="UNK encountered"):
        tok_leg.decode(ids, skip_special=False, on_unk="strict")

    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "n31.json"
        tok.save(p)
        loaded = AwwCleanroomTokenizerV3.load(p)
        assert loaded.decode_bytes(loaded.encode_bytes(b"\xff\xfe\x00hi")) == b"\xff\xfe\x00hi"
