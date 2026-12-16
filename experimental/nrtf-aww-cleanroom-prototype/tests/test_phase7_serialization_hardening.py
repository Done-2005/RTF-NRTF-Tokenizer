from __future__ import annotations
import json, copy, hashlib
from pathlib import Path
import pytest
sys_path = str(Path(__file__).resolve().parents[1] / "src")
import sys; sys.path.insert(0, sys_path)
from nrtf_aww_cleanroom import AwwCleanroomTokenizer, TokenizerError

def fit():
    t=AwwCleanroomTokenizer(); t.fit(["hello world"]); return t

def good_payload():
    return fit().to_dict()

def test_load_valid_snapshot():
    p=good_payload(); t=AwwCleanroomTokenizer.from_dict(p); assert t.encode('hello',add_eos=False)

@pytest.mark.parametrize("mutate,exc", [
    (lambda p: p.pop('format'), TokenizerError),
    (lambda p: p.pop('vocab'), TokenizerError),
    (lambda p: p.__setitem__('format','bad'), TokenizerError),
    (lambda p: p.__setitem__('version',999), TokenizerError),
    (lambda p: p['config'].__setitem__('normalization','NFKC'), TokenizerError),
    (lambda p: p['config'].__setitem__('unknown_policy','boom'), TokenizerError),
    (lambda p: p['vocab'].__setitem__('<pad>',9), TokenizerError),
    (lambda p: p['vocab'].__setitem__('x',1), TokenizerError), # duplicate id
    (lambda p: p['vocab'].__setitem__('x','1'), TokenizerError),
    (lambda p: p['vocab'].__setitem__('x',99), TokenizerError), # non contiguous
])
def test_invalid_snapshots_fail_safely(mutate, exc):
    p=good_payload(); mutate(p)
    # if integrity not recomputed, may fail integrity; both are safe failure
    with pytest.raises(exc):
        AwwCleanroomTokenizer.from_dict(p)

def test_integrity_mismatch_detected():
    p=good_payload(); p['vocab']['hello']=3; # keep same but still same; change to add field
    p2=good_payload(); p2['config']['unknown_policy']='error' # but integrity unchanged
    with pytest.raises(TokenizerError):
        AwwCleanroomTokenizer.from_dict(p2)

def test_unexpected_fields_ignored_or_safe():
    p=good_payload(); p['extra']='x'; p['integrity']=AwwCleanroomTokenizer._integrity(p)
    # loader currently requires exact required keys? it checks missing; extra fields tolerated by dict; should be safe
    t=AwwCleanroomTokenizer.from_dict(p)
    assert t.encode('hello',add_eos=False)

def test_truncated_and_invalid_json(tmp_path):
    p=tmp_path/'bad.json'; p.write_text('{',encoding='utf-8')
    with pytest.raises(TokenizerError): AwwCleanroomTokenizer.load(p)
    p.write_text(json.dumps([1,2,3]),encoding='utf-8')
    with pytest.raises(TokenizerError): AwwCleanroomTokenizer.load(p)

def test_serialization_deterministic_and_fresh_process(tmp_path):
    t=fit(); p=tmp_path/'t.json'; t.save(p); b1=p.read_bytes(); t.save(p); b2=p.read_bytes(); assert b1==b2
    import subprocess, sys
    code="import sys,json; sys.path.insert(0,r'%s'); from nrtf_aww_cleanroom import AwwCleanroomTokenizer; t=AwwCleanroomTokenizer.load(r'%s'); print(t.vocab_size)" % (sys_path.replace('\\','\\\\'), str(p).replace('\\','\\\\'))
    r=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True)
    assert r.returncode==0
    assert r.stdout.strip()==str(t.vocab_size)

def test_large_malformed_structures_rejected():
    p=good_payload(); p['vocab']={'<pad>':0,'<unk>':1,'<eos>':2}
    # huge non-contiguous id
    p['vocab']['x']=10**6
    p['integrity']=AwwCleanroomTokenizer._integrity(p)
    with pytest.raises(TokenizerError):
        AwwCleanroomTokenizer.from_dict(p)
