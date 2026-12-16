# Phase 8 Tokenization Report

Both tokenizers were used through installed-package adapters only. No reimplementation of tokenizer behavior.
## NRTF AWW clean-room
- Adapter: `nrtf_aww_cleanroom`
- Vocab/specials/max_len: see `tokenization_stats.json`.
- Guards: `None`

| split | examples | non-EOS units | unk count | unk rate | truncated | min | max | mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 480 | 4198 | 0 | 0.000000 | 0 | 8 | 21 | 9.746 |
| val | 60 | 506 | 54 | 0.106719 | 0 | 8 | 17 | 9.433 |
| test | 60 | 535 | 61 | 0.114019 | 0 | 8 | 17 | 9.917 |

Round-trip examples and empty-input behavior are recorded in `tokenization_stats.json`.
## RTF frozen atoms
- Adapter: `rtf_atoms`
- Vocab/specials/max_len: see `tokenization_stats.json`.
- Guards: `[{'code': 'V01', 'status': 'PASS', 'detail': "specials present: ['<eos>', '<pad>', '<unk>']"}, {'code': 'V02', 'status': 'PASS', 'detail': 'ids contiguous 0..456: True'}, {'code': 'V03', 'status': 'PASS', 'detail': 'stoi/itos bijective: True'}, {'code': 'V04', 'status': 'PASS', 'detail': 'atoms symbols parseable: []'}, {'code': 'V05', 'status': 'PASS', 'detail': 'reverse-map sample ok: 1'}]`

| split | examples | non-EOS units | unk count | unk rate | truncated | min | max | mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 480 | 12312 | 0 | 0.000000 | 0 | 18 | 62 | 26.650 |
| val | 60 | 1438 | 49 | 0.034075 | 0 | 18 | 44 | 24.967 |
| test | 60 | 1606 | 45 | 0.028020 | 0 | 18 | 50 | 27.767 |

Round-trip examples and empty-input behavior are recorded in `tokenization_stats.json`.

## Limitation
- RTF atoms encode text into `[T,R,V]` atom symbols; NRTF AWW encodes whitespace-delimited words. Token counts, vocab, and OOV are not directly comparable as quality signals.
