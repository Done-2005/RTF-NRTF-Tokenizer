from __future__ import annotations
import json, random, string, unicodedata, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nrtf_aww_cleanroom import AwwCleanroomTokenizer, AwwTokenizerConfig, TokenizerError

RNG_SEED=1337

def test_unicode_nfc_nfd_equivalence_cases():
    t=AwwCleanroomTokenizer()
    samples=["café","naïve","coöperate","Ångström"]
    # add decomposed forms
    all_forms=[]
    for s in samples:
        all_forms.append(unicodedata.normalize('NFC',s))
        all_forms.append(unicodedata.normalize('NFD',s))
    t.fit(all_forms)
    for s in samples:
        nfc=unicodedata.normalize('NFC',s)
        nfd=unicodedata.normalize('NFD',s)
        assert t.encode(nfc,add_eos=False)==t.encode(nfd,add_eos=False)
        assert t.decode(t.encode(nfd,add_eos=False),skip_special=False)==nfc

@pytest.mark.parametrize("text", [
    "Привет мир", "こんにちは 世界", "你好 世界", "مرحبا بالعالم", "hello мир 世界", "שלום עולם",
    "e\u0301 x", "a\u0300\u0327", "😀 smile", "math 𝔘𝔫𝔦𝔠𝔬𝔡𝔢", "zero\u200bwidth", "nbsp\u00a0space"
])
def test_unicode_diverse_scripts(text):
    t=AwwCleanroomTokenizer().fit([text, "hello world"])
    ids=t.encode(text,add_eos=False)
    dec=t.decode(ids,skip_special=False)
    # decode returns NFC-normalized token strings joined by spaces
    expected=" ".join(unicodedata.normalize('NFC',text).split())
    assert dec==expected

def test_whitespace_variants():
    t=AwwCleanroomTokenizer().fit(["a b c"])
    base=t.encode("a b c",add_eos=False)
    variants=["a\tb\nc"," a  b   c ","\n\ta b c\t\n","a\r\nb\rc"]
    for v in variants:
        assert t.encode(v,add_eos=False)==base
    assert t.encode("   \t\n\r  ",add_eos=False)==[]

def test_vocab_determinism_reordered_and_repeated():
    texts=["alpha beta","beta gamma","alpha alpha"]
    t1=AwwCleanroomTokenizer().fit(texts)
    t2=AwwCleanroomTokenizer().fit(list(reversed(texts))*2)
    assert t1.token_to_id==t2.token_to_id

def test_special_token_collision_and_empty_vocab():
    t=AwwCleanroomTokenizer().fit(["<pad> <unk> <eos> hello"])
    # specials remain fixed; words include literals? they are in text but specials excluded as add-on? contract: specials fixed
    assert t.token_to_id['<pad>']==0 and t.token_to_id['<unk>']==1 and t.token_to_id['<eos>']==2
    t2=AwwCleanroomTokenizer().fit([])
    assert t2.vocab_size==3
    assert t2.encode("",add_eos=False)==[]

def test_large_vocab_deterministic():
    rng=random.Random(RNG_SEED)
    words=[f"w{i}_{rng.randint(0,9999)}" for i in range(2000)]
    text=" ".join(words)
    t1=AwwCleanroomTokenizer().fit([text])
    t2=AwwCleanroomTokenizer().fit([text])
    assert t1.token_to_id==t2.token_to_id
    assert t1.vocab_size==2003

def test_invalid_inputs_and_types():
    t=AwwCleanroomTokenizer().fit(["hello"])
    with pytest.raises(TokenizerError): t.encode(123) # type: ignore
    with pytest.raises(TokenizerError): t.decode("1,2") # type: ignore
    with pytest.raises(TokenizerError): t.decode([1.5]) # type: ignore
    with pytest.raises(TokenizerError): t.decode([10**9])
    with pytest.raises(TokenizerError): t.decode([-5])

def test_boolean_ids_rejected():
    t=AwwCleanroomTokenizer().fit(["hello"])
    with pytest.raises(TokenizerError): t.decode([True])
    with pytest.raises(TokenizerError): t.decode([False])

def test_long_sequence_roundtrip():
    t=AwwCleanroomTokenizer().fit(["a b c d e"])
    ids=t.encode(("a b c d e "*500).strip(), add_eos=False)
    dec=t.decode(ids,skip_special=False)
    assert dec==("a b c d e "*500).strip()

def test_encode_decode_consistency_documented_contract():
    t=AwwCleanroomTokenizer().fit(["hello world café"])
    text="hello café world unknown"
    ids=t.encode(text,add_eos=True)
    dec=t.decode(ids)
    # unknown mapped to unk and skipped by default decode? skip_special True removes <unk>
    assert dec=="hello café world"

def test_property_like_randomized_unicode_whitespace(tmp_path):
    rng=random.Random(RNG_SEED)
    base_words=["alpha","beta","café","Привет","世界","😀","comb\u0301"]
    for _ in range(100):
        words=[rng.choice(base_words) for _ in range(rng.randint(0,20))]
        sep=rng.choice([' ','  ','\t','\n',' \n\t '])
        text=sep.join(words)
        norm=unicodedata.normalize('NFC',text)
        expected=norm.split()
        t=AwwCleanroomTokenizer().fit([text])
        ids=t.encode(text,add_eos=False)
        dec=t.decode(ids,skip_special=False)
        assert dec==" ".join(expected)
