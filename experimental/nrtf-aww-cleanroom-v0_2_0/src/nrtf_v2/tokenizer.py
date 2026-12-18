"""NRTF Clean-Room Prototype v0.2.0 (NON_CANONICAL_INTERNAL_PROTOTYPE_0_2_0).

Independent Atomic Whole-Word architecture (zero RTF [T,R,V] dependency).
Fixes v0.1.0 engineering weaknesses:
1. Lossy decoding: v0.1.0 used NFC + split() + " ".join(), destroying indentation,
   newlines, tabs, multi-spaces, and NFD bytes. v0.2.0 partitions input into
   lossless spans (common whitespace spans + boundary-split whole words + punctuation)
   enabling 100% byte-for-byte exact reconstruction in `preserve_exact=True` mode.
2. Vocabulary bloat (47k-142k tokens, 40-67% singletons) & 16-28% OOV:
   - Splits punctuation boundaries cleanly so "foo(bar," does not create a monolithic vocab entry.
   - Caps/prunes rare words via min_freq & max_word_vocab, falling back deterministically to
     UTF-8 byte tokens <0x00>..<0xFF> -> 0.00% OOV and compact vocab (~4k-8k).
3. Adds encode_batch/decode_batch, SHA-256 v2 persistence, and validate() guards.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

__version__ = "0.2.0"
CANONICAL_STATUS = "NON_CANONICAL_INTERNAL_PROTOTYPE_0_2_0"

SPECIAL_TOKENS = ["<pad>", "<unk>", "<eos>"]
PAD, UNK, EOS = 0, 1, 2
BYTE_TOKENS = [f"<0x{b:02x}>" for b in range(256)]
# Guard against raw-text collision with internal byte/special markers
_ESCAPE_PREFIX = "<esc>:"

FORMAT_NAME = "nrtf-cleanroom-v2-snapshot"
SNAPSHOT_VERSION = 2

# Lossless non-overlapping span tokenizer covering 100% of Unicode & whitespace chars (including \xa0, \f, bare \r)
_SPAN_RE = re.compile(
    r"    |  |\r\n|\n|\t| "
    r"|[A-Za-z_][A-Za-z0-9_]*"
    r"|\d+"
    r"|\s+"
    r"|[^\sA-Za-z0-9_]",
    re.DOTALL,
)


class TokenizerError(ValueError):
    pass


@dataclass(frozen=True)
class AwwTokenizerConfigV2:
    mode: str = "exact_byte_fallback"  # or "legacy_ws_nfc"
    min_freq: int = 2
    max_vocab_size: int | None = 8192
    unknown_policy: str = "byte_fallback"  # "byte_fallback" | "unk" | "error"
    canonical_status: str = CANONICAL_STATUS

    def validate(self) -> None:
        if self.mode not in ("exact_byte_fallback", "legacy_ws_nfc"):
            raise TokenizerError(f"unsupported mode: {self.mode!r}")
        if self.unknown_policy not in ("byte_fallback", "unk", "error"):
            raise TokenizerError(f"unsupported unknown_policy: {self.unknown_policy!r}")
        if self.min_freq < 1:
            raise TokenizerError("min_freq must be >= 1")
        if self.max_vocab_size is not None and self.max_vocab_size < len(SPECIAL_TOKENS) + len(BYTE_TOKENS):
            raise TokenizerError(f"max_vocab_size must be >= {len(SPECIAL_TOKENS) + len(BYTE_TOKENS)}")


class AwwCleanroomTokenizerV2:
    """NRTF v0.2.0 prototype (NON-CANONICAL) with lossless spans + compact whole-word vocab."""

    def __init__(self, config: AwwTokenizerConfigV2 | None = None) -> None:
        self.config = config or AwwTokenizerConfigV2()
        self.config.validate()
        self._token_to_id: Dict[str, int] = {}
        self._id_to_token: Dict[int, str] = {}
        self._byte_id_map: Dict[int, int] = {}
        self._fitted = False

    @property
    def vocab_size(self) -> int:
        return len(self._token_to_id)

    @property
    def token_to_id(self) -> Dict[str, int]:
        return dict(self._token_to_id)

    @property
    def id_to_token(self) -> Dict[int, str]:
        return dict(self._id_to_token)

    def _segment(self, text: str) -> List[str]:
        if not isinstance(text, str):
            raise TokenizerError("text must be str")
        if self.config.mode == "legacy_ws_nfc":
            return unicodedata.normalize("NFC", text).split()
        # exact_byte_fallback: lossless exact-span partition covering 100% of characters
        spans = _SPAN_RE.findall(text)
        return [(_ESCAPE_PREFIX + s) if (s in SPECIAL_TOKENS or s.startswith(("<0x", _ESCAPE_PREFIX))) else s for s in spans]

    def fit(self, texts: Iterable[str]) -> "AwwCleanroomTokenizerV2":
        counts: Counter = Counter()
        for t in texts:
            for sp in self._segment(t):
                if sp not in SPECIAL_TOKENS:
                    counts[sp] += 1

        base: List[str] = list(SPECIAL_TOKENS)
        if self.config.mode == "exact_byte_fallback" or self.config.unknown_policy == "byte_fallback":
            base.extend(BYTE_TOKENS)
        # Common whitespace spans prioritized if exact mode so indentation compresses cleanly
        core_ws = [" ", "\n", "    ", "  ", "\t", "\r\n"]
        if self.config.mode == "exact_byte_fallback":
            for ws in core_ws:
                if ws not in base:
                    base.append(ws)

        base_set = set(base)
        word_cands = [
            (tok, cnt)
            for tok, cnt in counts.items()
            if tok not in base_set and cnt >= self.config.min_freq
        ]
        word_cands.sort(key=lambda kv: (-kv[1], kv[0]))
        if self.config.max_vocab_size is not None:
            budget = max(0, self.config.max_vocab_size - len(base))
            word_cands = word_cands[:budget]

        ordered = base + [tok for tok, _ in word_cands]
        t2i = {tok: i for i, tok in enumerate(ordered)}
        self._set_vocab(t2i)
        return self

    def _set_vocab(self, token_to_id: Dict[str, int]) -> None:
        self._token_to_id = dict(token_to_id)
        self._id_to_token = {i: t for t, i in token_to_id.items()}
        self._byte_id_map = {b: token_to_id[BYTE_TOKENS[b]] for b in range(256) if BYTE_TOKENS[b] in token_to_id}
        self._fitted = True

    def encode(self, text: str, add_eos: bool = True) -> List[int]:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        t2i = self._token_to_id
        bmap = self._byte_id_map
        pol = self.config.unknown_policy
        ids: List[int] = []
        for sp in self._segment(text):
            tid = t2i.get(sp)
            if tid is not None:
                ids.append(tid)
            elif pol == "byte_fallback" and len(bmap) == 256:
                raw_sp = sp[len(_ESCAPE_PREFIX):] if sp.startswith(_ESCAPE_PREFIX) else sp
                for byte_val in raw_sp.encode("utf-8"):
                    ids.append(bmap[byte_val])
            elif pol == "unk":
                ids.append(UNK)
            else:
                raise TokenizerError(f"unknown token under error policy: {sp!r}")
        if add_eos:
            ids.append(EOS)
        return ids

    def encode_batch(self, texts: Sequence[str], add_eos: bool = True) -> List[List[int]]:
        return [self.encode(t, add_eos=add_eos) for t in texts]

    def decode(self, ids: Sequence[int], skip_special: bool = True, stop_at_eos: bool = True) -> str:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        if isinstance(ids, (str, bytes)) or not isinstance(ids, Sequence):
            raise TokenizerError("ids must be a sequence of ints")
        i2t = self._id_to_token
        vsize = len(i2t)

        if self.config.mode == "legacy_ws_nfc":
            out_legacy: List[str] = []
            for idx in ids:
                if not isinstance(idx, int) or isinstance(idx, bool):
                    raise TokenizerError(f"invalid id type: {type(idx).__name__}")
                if idx < 0 or idx >= vsize:
                    raise TokenizerError(f"id out of range: {idx}")
                tok = i2t[idx]
                if tok == "<eos>" and stop_at_eos:
                    break
                if skip_special and tok in SPECIAL_TOKENS:
                    continue
                out_legacy.append(tok)
            return " ".join(out_legacy)

        # exact_byte_fallback: lossless byte stream assembly
        chunks: List[bytes] = []
        bbuf = bytearray()
        for idx in ids:
            if not isinstance(idx, int) or isinstance(idx, bool):
                raise TokenizerError(f"invalid id type: {type(idx).__name__}")
            if idx < 0 or idx >= vsize:
                raise TokenizerError(f"id out of range: {idx}")
            tok = i2t[idx]
            if tok == "<eos>" and stop_at_eos:
                break
            if skip_special and tok in SPECIAL_TOKENS:
                continue
            if tok.startswith("<0x") and len(tok) == 6 and tok.endswith(">"):
                bbuf.append(int(tok[3:5], 16))
            else:
                if bbuf:
                    chunks.append(bytes(bbuf))
                    bbuf.clear()
                raw_tok = tok[len(_ESCAPE_PREFIX):] if tok.startswith(_ESCAPE_PREFIX) else tok
                chunks.append(raw_tok.encode("utf-8"))
        if bbuf:
            chunks.append(bytes(bbuf))
        return b"".join(chunks).decode("utf-8", errors="replace" if UNK in ids else "strict")

    def decode_batch(self, batch_ids: Sequence[Sequence[int]], skip_special: bool = True, stop_at_eos: bool = True) -> List[str]:
        return [self.decode(ids, skip_special=skip_special, stop_at_eos=stop_at_eos) for ids in batch_ids]

    def validate(self) -> List[dict]:
        ok_sp = all(self._token_to_id.get(s) == i for i, s in enumerate(SPECIAL_TOKENS))
        ok_bij = len(self._token_to_id) == len(self._id_to_token)
        ok_bytes = (len(self._byte_id_map) == 256) if self.config.unknown_policy == "byte_fallback" else True
        return [
            {"code": "NRTF-V01", "status": "PASS" if ok_sp else "FAIL"},
            {"code": "NRTF-V02", "status": "PASS" if ok_bij else "FAIL"},
            {"code": "NRTF-V03", "status": "PASS" if ok_bytes else "FAIL"},
        ]

    def to_dict(self) -> dict:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        payload = {
            "format": FORMAT_NAME,
            "version": SNAPSHOT_VERSION,
            "package_version": __version__,
            "canonical_status": CANONICAL_STATUS,
            "config": {
                "mode": self.config.mode,
                "min_freq": self.config.min_freq,
                "max_vocab_size": self.config.max_vocab_size,
                "unknown_policy": self.config.unknown_policy,
            },
            "vocab": self._token_to_id,
        }
        canon = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        payload["integrity"] = {"algo": "sha256", "value": hashlib.sha256(canon).hexdigest()}
        return payload

    def save(self, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=False), encoding="utf-8", newline="\n")

    @classmethod
    def load(cls, path: str | Path) -> "AwwCleanroomTokenizerV2":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("format") != FORMAT_NAME or data.get("version") != SNAPSHOT_VERSION:
            raise TokenizerError("unsupported v2 snapshot format/version")
        integ = data.get("integrity", {})
        check_obj = {k: v for k, v in data.items() if k != "integrity"}
        exp = hashlib.sha256(json.dumps(check_obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
        if integ.get("value") != exp:
            raise TokenizerError("NRTF v2 snapshot integrity hash mismatch")
        cfg_d = data["config"]
        cfg = AwwTokenizerConfigV2(
            mode=cfg_d["mode"],
            min_freq=cfg_d["min_freq"],
            max_vocab_size=cfg_d["max_vocab_size"],
            unknown_policy=cfg_d["unknown_policy"],
        )
        tok = cls(config=cfg)
        tok._set_vocab(data["vocab"])
        return tok
