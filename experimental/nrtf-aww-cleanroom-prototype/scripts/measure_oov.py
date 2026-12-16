from __future__ import annotations

import json, csv, hashlib, argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from nrtf_aww_cleanroom import AwwCleanroomTokenizer


def sha256_file(p: Path):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for c in iter(lambda: f.read(65536), b''):
            h.update(c)
    return h.hexdigest()


def measure(corpus: Path, out_json: Path, out_csv: Path, split_ratio=0.8):
    text = corpus.read_text(encoding='utf-8')
    # simple deterministic line split; caller controls corpus
    lines = [l for l in text.splitlines() if l.strip()]
    cut = int(len(lines) * split_ratio)
    train, eval_lines = lines[:cut], lines[cut:]
    tok = AwwCleanroomTokenizer().fit(train)
    total=unk=0
    uniq=set(); uniq_unk=set()
    for line in eval_lines:
        for w in tok.normalize(line).split():
            uniq.add(w)
            total += 1
            ids = tok.encode(w, add_eos=False)
            if ids == [1]:
                unk += 1
                uniq_unk.add(w)
    res = {
        'corpus_path': str(corpus),
        'corpus_sha256': sha256_file(corpus),
        'corpus_rights_status': 'UNKNOWN_UNVERIFIED',
        'normalization': 'NFC',
        'tokenization_unit': 'whitespace-delimited word after NFC normalization',
        'split_ratio_train': split_ratio,
        'train_lines': len(train),
        'eval_lines': len(eval_lines),
        'total_token_occurrences': total,
        'unknown_token_occurrences': unk,
        'unique_token_types': len(uniq),
        'unique_unknown_token_types': len(uniq_unk),
        'occurrence_weighted_oov_rate': (unk/total) if total else None,
        'unique_type_oov_rate': (len(uniq_unk)/len(uniq)) if uniq else None,
        'historical_25_12_percent': 'HISTORICAL_UNVALIDATED',
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(res, indent=2), encoding='utf-8')
    with out_csv.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(res.keys()))
        w.writeheader(); w.writerow(res)
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--out-json', required=True)
    ap.add_argument('--out-csv', required=True)
    ap.add_argument('--split-ratio', type=float, default=0.8)
    args = ap.parse_args()
    r = measure(Path(args.corpus), Path(args.out_json), Path(args.out_csv), args.split_ratio)
    print(json.dumps(r, indent=2))
