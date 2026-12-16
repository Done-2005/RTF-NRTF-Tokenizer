from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nrtf_aww_cleanroom import AwwCleanroomTokenizer, AwwTokenizerConfig, TokenizerError


def fit_basic(policy="unk"):
    tok = AwwCleanroomTokenizer(AwwTokenizerConfig(unknown_policy=policy))
    tok.fit(["hello world", "hello there"])
    return tok


def test_single_word():
    tok = fit_basic()
    ids = tok.encode("hello", add_eos=False)
    assert ids == [tok.token_to_id["hello"]]


def test_multiple_whitespace_words():
    tok = fit_basic()
    ids = tok.encode("hello   world\nthere", add_eos=False)
    assert tok.decode(ids, skip_special=False) == "hello world there"


def test_repeated_words():
    tok = fit_basic()
    ids = tok.encode("hello hello world", add_eos=False)
    assert ids[0] == ids[1]


def test_empty_and_whitespace():
    tok = fit_basic()
    assert tok.encode("", add_eos=False) == []
    assert tok.encode("   \n\t  ", add_eos=False) == []
    assert tok.encode("", add_eos=True) == [2]


def test_leading_trailing_whitespace():
    tok = fit_basic()
    assert tok.encode("  hello world  ", add_eos=False) == tok.encode("hello world", add_eos=False)


def test_unicode_nfc_and_composed_decomposed():
    tok = AwwCleanroomTokenizer()
    composed = "caf\u00e9"
    decomposed = "cafe\u0301"
    tok.fit([composed])
    assert tok.encode(composed, add_eos=False) == tok.encode(decomposed, add_eos=False)
    assert tok.decode(tok.encode(decomposed, add_eos=False), skip_special=False) == composed


def test_non_latin_text():
    tok = AwwCleanroomTokenizer()
    tok.fit(["ÐŸÑ€Ð¸Ð²ÐµÑ‚ Ð¼Ð¸Ñ€", "ã“ã‚“ã«ã¡ã¯ ä¸–ç•Œ"])
    ids = tok.encode("ÐŸÑ€Ð¸Ð²ÐµÑ‚ Ð¼Ð¸Ñ€", add_eos=False)
    assert tok.decode(ids, skip_special=False) == "ÐŸÑ€Ð¸Ð²ÐµÑ‚ Ð¼Ð¸Ñ€"


def test_unknown_policies():
    tok_unk = fit_basic("unk")
    ids = tok_unk.encode("hello missing", add_eos=False)
    assert ids[1] == 1
    tok_err = fit_basic("error")
    with pytest.raises(TokenizerError):
        tok_err.encode("hello missing", add_eos=False)


def test_deterministic_vocab_construction():
    texts = ["b a", "a c", "b"]
    t1 = AwwCleanroomTokenizer().fit(texts)
    t2 = AwwCleanroomTokenizer().fit(list(reversed(texts)))
    assert t1.token_to_id == t2.token_to_id


def test_valid_ids_and_eos_handling():
    tok = fit_basic()
    ids = tok.encode("hello world")
    assert ids[-1] == 2
    assert tok.decode(ids) == "hello world"
    assert tok.decode(ids, stop_at_eos=False, skip_special=False).endswith("<eos>")


def test_invalid_id_handling():
    tok = fit_basic()
    with pytest.raises(TokenizerError):
        tok.decode([-1])
    with pytest.raises(TokenizerError):
        tok.decode([999])
    with pytest.raises(TokenizerError):
        tok.decode([True, False])
    with pytest.raises(TokenizerError):
        tok.decode(["1"])


def test_serialization_round_trip_and_determinism(tmp_path):
    tok = fit_basic()
    p = tmp_path / "tok.json"
    tok.save(p)
    b1 = p.read_bytes()
    tok.save(p)
    b2 = p.read_bytes()
    assert b1 == b2
    tok2 = AwwCleanroomTokenizer.load(p)
    assert tok2.token_to_id == tok.token_to_id
    assert tok2.encode("hello world") == tok.encode("hello world")


def test_fresh_process_load(tmp_path):
    tok = fit_basic()
    p = tmp_path / "tok.json"
    tok.save(p)
    code = (
        "import json,sys;"
        "from pathlib import Path;"
        "sys.path.insert(0,r'%s');"
        "from nrtf_aww_cleanroom import AwwCleanroomTokenizer;"
        "t=AwwCleanroomTokenizer.load(r'%s');"
        "print(json.dumps(t.encode('hello world')))"
    ) % (str(Path(__file__).resolve().parents[1] / 'src').replace('\\','\\\\'), str(p).replace('\\','\\\\'))
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    assert json.loads(r.stdout.strip()) == tok.encode("hello world")


def test_corrupted_payload_rejection(tmp_path):
    tok = fit_basic()
    p = tmp_path / "tok.json"
    tok.save(p)
    payload = json.loads(p.read_text(encoding="utf-8"))
    payload["vocab"]["hello"] = 999999
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(TokenizerError):
        AwwCleanroomTokenizer.load(bad)


def test_missing_fields_invalid_vocab(tmp_path):
    p = tmp_path / "missing.json"
    p.write_text(json.dumps({"format":"nrtf-aww-cleanroom-snapshot"}), encoding="utf-8")
    with pytest.raises(TokenizerError):
        AwwCleanroomTokenizer.load(p)
    tok = fit_basic()
    payload = tok.to_dict()
    payload["vocab"] = {"<pad>":0,"<unk>":1,"<eos>":2,"x":"bad"}
    payload["integrity"] = AwwCleanroomTokenizer._integrity(payload)
    p2 = tmp_path / "badvocab.json"
    p2.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(TokenizerError):
        AwwCleanroomTokenizer.load(p2)
