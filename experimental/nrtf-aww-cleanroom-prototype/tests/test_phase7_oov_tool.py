from __future__ import annotations
import csv, json, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import importlib.util
spec=importlib.util.spec_from_file_location('measure_oov', Path(__file__).resolve().parents[1]/'scripts'/'measure_oov.py')
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
measure=mod.measure


def test_oov_known_answer(tmp_path):
    corpus=tmp_path/'corpus.txt'
    lines=['a b c','a b','a c','b c','a d e']
    corpus.write_text('\n'.join(lines),encoding='utf-8')
    out_json=tmp_path/'oov.json'; out_csv=tmp_path/'oov.csv'
    res=measure(corpus,out_json,out_csv,split_ratio=0.8)
    assert res['train_lines']==4
    assert res['eval_lines']==1
    assert res['total_token_occurrences']==3
    assert res['unknown_token_occurrences']==2
    assert res['unique_token_types']==3
    assert res['unique_unknown_token_types']==2
    assert abs(res['occurrence_weighted_oov_rate'] - (2/3)) < 1e-9
    assert abs(res['unique_type_oov_rate'] - (2/3)) < 1e-9
    assert res['historical_25_12_percent']=='HISTORICAL_UNVALIDATED'
    loaded=json.loads(out_json.read_text(encoding='utf-8'))
    assert loaded==res
    with out_csv.open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==1
    assert rows[0]['total_token_occurrences']=='3'


def test_oov_empty_eval(tmp_path):
    corpus=tmp_path/'c.txt'; corpus.write_text('a b\n',encoding='utf-8')
    res=measure(corpus,tmp_path/'o.json',tmp_path/'o.csv',split_ratio=1.0)
    assert res['eval_lines']==0
    assert res['occurrence_weighted_oov_rate'] is None
