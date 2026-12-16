# NRTF Phase 6 - Architecture and Contract

**Date:** 2026-12-02T22:28:47.100813+00:00

## Identity
- Distribution: `nrtf-aww-cleanroom-prototype`
- Import: `nrtf_aww_cleanroom`
- Version: `0.1.0`
- Status: internal research/evaluation prototype; rights/distribution review pending; NOT original AWW 0.1.0 repair.

## Implemented contract
| Area | Behavior |
|---|---|
| Normalization | Explicit NFC via `unicodedata.normalize('NFC', text)` before tokenization |
| Token boundaries | Whitespace-delimited atomic words via `normalized.split()` |
| Specials | `<pad>=0, <unk>=1, <eos>=2` fixed |
| Vocab build | Specials + sorted unique words (excluding specials) |
| Unknown policy | `unk` maps to `<unk>`; `error` raises `TokenizerError` |
| Encode | Returns token IDs; `add_eos=True` appends EOS by default |
| Decode | Strict ID validation: int only, no bool, range checked; default stops at EOS and skips specials |
| Serialization | Deterministic JSON snapshot v1 with SHA-256 integrity over canonical payload |
| Load validation | Checks format/version/config/vocab/integrity/specials/contiguity/uniqueness |
| Fresh process | Verified by subprocess load/encode test |

## Explicit exclusions
No casing, punctuation splitting/normalization, stemming, subword/BPE, byte fallback, dynamic vocab, RTF coupling.
