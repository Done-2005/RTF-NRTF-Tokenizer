from __future__ import annotations
import json, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nrtf_aww_cleanroom import AwwCleanroomTokenizer, TokenizerError

def fit():
    t=AwwCleanroomTokenizer(); t.fit(["hello world","alpha beta"]); return t

CASES=[]
# build matrix scenarios: sequences as token ids
# vocab: pad0 unk1 eos2 hello3 world4 alpha5 beta6? depends fit; compute dynamically

def ids_for(t, toks):
    m=t.token_to_id
    return [m[x] for x in toks]

@pytest.mark.parametrize("stop_at_eos,skip_special", [(True,True),(True,False),(False,True),(False,False)])
def test_decode_matrix_exhaustive(stop_at_eos, skip_special):
    t=fit()
    hello,world=t.token_to_id['hello'],t.token_to_id['world']
    PAD,UNK,EOS=0,1,2
    scenarios={
        'eos_begin':[EOS,hello,world],
        'eos_middle':[hello,EOS,world],
        'eos_end':[hello,world,EOS],
        'after_eos_tokens':[hello,EOS,world,hello],
        'multiple_eos':[hello,EOS,EOS,world],
        'pad_before_after_eos':[PAD,hello,EOS,PAD,world],
        'unk_before_after_eos':[UNK,hello,EOS,UNK,world],
        'empty':[],
        'only_specials':[PAD,UNK,EOS],
        'only_eos':[EOS],
    }
    for name,seq in scenarios.items():
        out=t.decode(seq, skip_special=skip_special, stop_at_eos=stop_at_eos)
        # deterministic
        out2=t.decode(seq, skip_special=skip_special, stop_at_eos=stop_at_eos)
        assert out==out2
        # compute expected
        expected=[]
        for idx in seq:
            tok=t.id_to_token[idx]
            if tok=='<eos>' and stop_at_eos:
                break
            if skip_special and tok in ['<pad>','<unk>','<eos>']:
                continue
            expected.append(tok)
        assert out==' '.join(expected), (name,seq,stop_at_eos,skip_special,out,expected)

def test_decode_default_behavior_documented():
    t=fit()
    hello=t.token_to_id['hello']; world=t.token_to_id['world']
    seq=[hello,2,world]
    assert t.decode(seq) == 'hello'
    assert t.decode(seq, skip_special=True, stop_at_eos=True)=='hello'
