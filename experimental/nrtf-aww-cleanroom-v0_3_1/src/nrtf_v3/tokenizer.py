"""NRTF Clean-Room Prototype v0.3.0 (NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0).

Strictly separated from RTF (zero RTF [T,R,V] dependencies).
Fixes Phase 7 Stage 2 bottlenecks & edge defects (DEF-NRTF-01..04):
1. DEF-NRTF-01: Eliminates per-token isinstance/startswith/encode/int(...,16) inside decode()
   by precomputing an immutable _id_to_bytes: tuple[bytes, ...] lookup table once on fit/load.
2. DEF-NRTF-02: Extends _SPAN_RE & core whitespace indents (8/12/16 spaces, newlines+indent,
   multi-char code ops) + lossless subword chunking on OOV identifiers + fast '<' escape check
   + bounded OOV/known encode lookup cache (slashing <0x..> byte fallback & speeding up encode).
3. DEF-NRTF-03: Removes global UTF-8 errors='replace' masking when UNK is present; validates UTF-8
   strictly across all emitted segments, placing U+FFFD strictly at explicit UNK positions if requested.
4. DEF-NRTF-04: Adds native encode_bytes()/decode_bytes() (supporting NUL \x00 & raw bytes), enforces
   strict UTF-8 surrogate check on str encode, verifies full 256-byte table & contiguous vocab on load().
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

__version__ = "0.3.1"
CANONICAL_STATUS = "NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1"

SPECIAL_TOKENS = ["<pad>", "<unk>", "<eos>"]
PAD, UNK, EOS = 0, 1, 2
BYTE_TOKENS = [f"<0x{b:02x}>" for b in range(256)]
_ESCAPE_PREFIX = "<esc>:"

FORMAT_NAME = "nrtf-cleanroom-v3-snapshot"
SNAPSHOT_VERSION = 3

# Lossless span partition capturing multi-level Python indentation, multi-char operators, words, digits & every char
_SPAN_RE = re.compile(
    r"\n                |\n            |\n        |\n    |"
    r"                |            |        |    |  |"
    r"\r\n|\n|\t| |"
    r"==|!=|<=|>=|:=|->|\*\*|//|"
    r"[A-Za-z_][A-Za-z0-9_]*|"
    r"\d+|"
    r"\s+|"
    r"[^\sA-Za-z0-9_]",
    re.DOTALL,
)
_SUBCHUNK_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z]|_|\d|\b)|[A-Z]?[a-z0-9]+|_+|[0-9]+|.")

_CORE_WS_SEED = [
    " ", "\n", "  ", "    ", "        ", "            ", "                ",
    "\t", "\r\n", "\n    ", "\n        ", "\n            ", "\n                ",
    "==", "!=", "<=", ">=", ":=", "->", "**", "//",
]


class TokenizerError(ValueError):
    pass


@dataclass(frozen=True)
class AwwTokenizerConfigV3:
    mode: str = "exact_byte_fallback"  # or "legacy_ws_nfc"
    min_freq: int = 2
    max_vocab_size: int | None = 8192
    unknown_policy: str = "byte_fallback"  # "byte_fallback" | "unk" | "error"
    subword_fallback: bool = True
    canonical_status: str = CANONICAL_STATUS

    def validate(self) -> None:
        if self.mode not in ("exact_byte_fallback", "legacy_ws_nfc"):
            raise TokenizerError(f"unsupported mode: {self.mode!r}")
        if self.unknown_policy not in ("byte_fallback", "unk", "error"):
            raise TokenizerError(f"unsupported unknown_policy: {self.unknown_policy!r}")
        if self.min_freq < 1:
            raise TokenizerError("min_freq must be >= 1")
        min_req = len(SPECIAL_TOKENS) + (len(BYTE_TOKENS) if self.unknown_policy == "byte_fallback" else 0)
        if self.max_vocab_size is not None and self.max_vocab_size < min_req:
            raise TokenizerError(f"max_vocab_size must be >= {min_req}")


class AwwCleanroomTokenizerV3:
    """NRTF v0.3.0 optimized prototype (NON-CANONICAL) preserving byte-exact round-trip & <=8k vocab."""

    def __init__(self, config: AwwTokenizerConfigV3 | None = None) -> None:
        self.config = config or AwwTokenizerConfigV3()
        self.config.validate()
        self._token_to_id: Dict[str, int] = {}
        self._id_to_token: List[str] = []
        self._id_to_bytes: tuple[bytes, ...] = ()
        self._byte_ids: tuple[int, ...] = ()
        self._encode_span_cache: Dict[str, tuple[int, ...]] = {}
        self._fitted = False

    @property
    def vocab_size(self) -> int:
        return len(self._id_to_token)

    @property
    def token_to_id(self) -> Dict[str, int]:
        return dict(self._token_to_id)

    @property
    def id_to_token(self) -> Dict[int, str]:
        return {i: t for i, t in enumerate(self._id_to_token)}

    @staticmethod
    def _escape_if_needed(sp: str) -> str:
        # Single fast char check avoids .startswith overhead on >99% of spans
        if sp and sp[0] == "<":
            if sp in SPECIAL_TOKENS or sp.startswith(("<0x", _ESCAPE_PREFIX)):
                return _ESCAPE_PREFIX + sp
        return sp

    def _segment(self, text: str) -> List[str]:
        if type(text) is not str:
            raise TokenizerError("text must be str")
        if self.config.mode == "legacy_ws_nfc":
            return unicodedata.normalize("NFC", text).split()
        spans = _SPAN_RE.findall(text)
        esc = self._escape_if_needed
        return [esc(s) if (s and s[0] == "<") else s for s in spans]

    def fit(self, texts: Iterable[str]) -> "AwwCleanroomTokenizerV3":
        counts: Counter = Counter()
        for t in texts:
            if type(t) is not str:
                raise TokenizerError("texts items must be str")
            try:
                t.encode("utf-8")
            except UnicodeEncodeError as exc:
                raise TokenizerError("Input contains invalid UTF-8 lone surrogate") from exc
            for sp in self._segment(t):
                if sp not in SPECIAL_TOKENS:
                    counts[sp] += 1
                    # Also credit lossless snake/camel sub-chunks so rare compound words compress cleanly
                    if self.config.subword_fallback and len(sp) > 4 and ("_" in sp or any(c.isupper() for c in sp[1:])) and not sp.startswith(_ESCAPE_PREFIX):
                        chunks = _SUBCHUNK_RE.findall(sp)
                        if len(chunks) > 1 and "".join(chunks) == sp:
                            for ch in chunks:
                                counts[self._escape_if_needed(ch)] += 1

        base: List[str] = list(SPECIAL_TOKENS)
        if self.config.mode == "exact_byte_fallback" or self.config.unknown_policy == "byte_fallback":
            base.extend(BYTE_TOKENS)
        if self.config.mode == "exact_byte_fallback":
            base_set_tmp = set(base)
            mv = self.config.max_vocab_size
            for ws in _CORE_WS_SEED:
                if mv is not None and len(base) >= mv:
                    break
                if ws not in base_set_tmp:
                    base.append(ws)
                    base_set_tmp.add(ws)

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
        if not isinstance(token_to_id, dict) or not token_to_id:
            raise TokenizerError("token_to_id must be a non-empty dict")
        vsize = len(token_to_id)
        if self.config.max_vocab_size is not None and vsize > self.config.max_vocab_size:
            raise TokenizerError(f"vocab size {vsize} exceeds max_vocab_size={self.config.max_vocab_size}")
        id_to_tok: List[str | None] = [None] * vsize
        for tok, idx in token_to_id.items():
            if type(idx) is not int or idx < 0 or idx >= vsize:
                raise TokenizerError(f"non-contiguous or invalid token id {idx!r} for {tok!r}")
            if id_to_tok[idx] is not None:
                raise TokenizerError(f"duplicate token id {idx}")
            id_to_tok[idx] = tok

        ordered_toks: List[str] = [t for t in id_to_tok]  # type: ignore
        for i, sp in enumerate(SPECIAL_TOKENS):
            if i >= len(ordered_toks) or ordered_toks[i] != sp:
                raise TokenizerError(f"special token mismatch at index {i}: expected {sp!r}")

        # Precompute exact raw byte tuple for C-speed zero-parse decode()
        bytes_table: List[bytes] = []
        for idx, tok in enumerate(ordered_toks):
            if idx < len(SPECIAL_TOKENS):
                bytes_table.append(b"")
            elif tok[0] == "<" and len(tok) == 6 and tok.startswith("<0x") and tok.endswith(">"):
                try:
                    bytes_table.append(bytes((int(tok[3:5], 16),)))
                except ValueError as exc:
                    raise TokenizerError(f"invalid hex byte token: {tok!r}") from exc
            elif tok[0] == "<" and tok.startswith(_ESCAPE_PREFIX):
                bytes_table.append(tok[len(_ESCAPE_PREFIX):].encode("utf-8"))
            else:
                bytes_table.append(tok.encode("utf-8"))

        byte_ids_list: List[int] = []
        for bt in BYTE_TOKENS:
            bid = token_to_id.get(bt)
            if bid is not None:
                byte_ids_list.append(bid)
        if self.config.unknown_policy == "byte_fallback" and len(byte_ids_list) != 256:
            raise TokenizerError("unknown_policy='byte_fallback' requires complete 256 <0x00>..<0xFF> tokens")

        self._token_to_id = dict(token_to_id)
        self._id_to_token = ordered_toks
        self._id_to_bytes = tuple(bytes_table)
        self._byte_ids = tuple(byte_ids_list)
        self._encode_span_cache.clear()
        self._fitted = True

    def _resolve_miss(self, sp: str) -> tuple[int, ...]:
        cached = self._encode_span_cache.get(sp)
        if cached is not None:
            return cached

        t2i = self._token_to_id
        pol = self.config.unknown_policy
        is_esc = sp[0] == "<" and sp.startswith(_ESCAPE_PREFIX)
        raw_sp = sp[len(_ESCAPE_PREFIX):] if is_esc else sp

        # Try lossless subword decomposition before per-byte fallback
        if self.config.subword_fallback and not is_esc and len(raw_sp) > 3 and not raw_sp.isspace():
            chunks = _SUBCHUNK_RE.findall(raw_sp)
            if len(chunks) > 1 and "".join(chunks) == raw_sp:
                seq: List[int] = []
                esc_fn = self._escape_if_needed
                b_ids = self._byte_ids
                for ch in chunks:
                    c_sp = esc_fn(ch) if ch[0] == "<" else ch
                    cid = t2i.get(c_sp)
                    if cid is not None:
                        seq.append(cid)
                    elif pol == "byte_fallback":
                        for bv in ch.encode("utf-8"):
                            seq.append(b_ids[bv])
                    elif pol == "unk":
                        seq.append(UNK)
                    else:
                        raise TokenizerError(f"unknown subchunk under error policy: {ch!r}")
                res = tuple(seq)
                if len(self._encode_span_cache) < 65536:
                    self._encode_span_cache[sp] = res
                return res

        if pol == "byte_fallback":
            b_ids = self._byte_ids
            res = tuple(b_ids[bv] for bv in raw_sp.encode("utf-8"))
            if len(self._encode_span_cache) < 65536:
                self._encode_span_cache[sp] = res
            return res
        if pol == "unk":
            return (UNK,)
        raise TokenizerError(f"unknown token under error policy: {sp!r}")

    def encode(self, text: str, add_eos: bool = True) -> List[int]:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        if type(text) is not str:
            raise TokenizerError("text must be str")
        try:
            text.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise TokenizerError("Input text contains invalid UTF-8 lone surrogate; use encode_bytes() for raw bytes") from exc

        t2i = self._token_to_id
        t2i_get = t2i.get
        if self.config.mode == "legacy_ws_nfc":
            ids: List[int] = []
            append = ids.append
            extend = ids.extend
            miss = self._resolve_miss
            for sp in unicodedata.normalize("NFC", text).split():
                tid = t2i_get(sp)
                if tid is not None:
                    append(tid)
                else:
                    extend(miss(sp))
            if add_eos:
                append(EOS)
            return ids

        # Exact mode fast path: direct findall + inline collision guard + inline cache/extend
        spans = _SPAN_RE.findall(text)
        ids = []
        append = ids.append
        extend = ids.extend
        miss = self._resolve_miss
        esc = self._escape_if_needed
        for s in spans:
            sp = esc(s) if (s and s[0] == "<") else s
            tid = t2i_get(sp)
            if tid is not None:
                append(tid)
            else:
                extend(miss(sp))
        if add_eos:
            append(EOS)
        return ids

    def encode_bytes(self, data: bytes, add_eos: bool = True) -> List[int]:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TokenizerError("data must be bytes-like")
        raw = bytes(data)
        try:
            return self.encode(raw.decode("utf-8", errors="strict"), add_eos=add_eos)
        except UnicodeDecodeError:
            if self.config.unknown_policy != "byte_fallback":
                raise TokenizerError("Non-UTF-8 raw bytes require unknown_policy='byte_fallback'")
            b_ids = self._byte_ids
            out = [b_ids[bv] for bv in raw]
            if add_eos:
                out.append(EOS)
            return out

    def encode_batch(self, texts: Sequence[str], add_eos: bool = True) -> List[List[int]]:
        fn = self.encode
        return [fn(t, add_eos=add_eos) for t in texts]

    def decode_bytes(self, ids: Sequence[int], skip_special: bool = True, stop_at_eos: bool = True, on_unk: str = "strict") -> bytes:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        if isinstance(ids, (str, bytes, bytearray)) or not isinstance(ids, Sequence):
            raise TokenizerError("ids must be a sequence of ints")
        if on_unk not in ("strict", "replace"):
            raise TokenizerError(f"invalid on_unk policy: {on_unk!r}")
        if self.config.mode == "legacy_ws_nfc":
            return self.decode(ids, skip_special=skip_special, stop_at_eos=stop_at_eos).encode("utf-8")

        i2b = self._id_to_bytes
        vsize = len(i2b)
        chunks: List[bytes] = []
        append = chunks.append
        for idx in ids:
            if type(idx) is not int:
                raise TokenizerError(f"invalid id type: {type(idx).__name__}")
            if idx < 0 or idx >= vsize:
                raise TokenizerError(f"id out of range: {idx}")
            if idx == EOS and stop_at_eos:
                break
            if idx == UNK:
                if on_unk == "strict" and not skip_special:
                    raise TokenizerError("UNK encountered with on_unk='strict'")
                if not skip_special:
                    append(b"\xef\xbf\xbd")
                continue
            if idx < 3 and skip_special:
                continue
            append(i2b[idx])
        return b"".join(chunks)

    def decode(self, ids: Sequence[int], skip_special: bool = True, stop_at_eos: bool = True, on_unk: str = "strict") -> str:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        if isinstance(ids, (str, bytes, bytearray)) or not isinstance(ids, Sequence):
            raise TokenizerError("ids must be a sequence of ints")
        if self.config.mode == "legacy_ws_nfc":
            i2t = self._id_to_token
            vsize = len(i2t)
            out_legacy: List[str] = []
            for idx in ids:
                if type(idx) is not int:
                    raise TokenizerError(f"invalid id type: {type(idx).__name__}")
                if idx < 0 or idx >= vsize:
                    raise TokenizerError(f"id out of range: {idx}")
                tok = i2t[idx]
                if tok == "<eos>" and stop_at_eos:
                    break
                if idx == UNK and on_unk == "strict" and not skip_special:
                    raise TokenizerError("UNK encountered under on_unk='strict'")
                if skip_special and idx < 3:
                    continue
                out_legacy.append(tok)
            return " ".join(out_legacy)

        # Strict UTF-8 validation across all segments (replacing strictly at UNK slots only when skip_special=False & on_unk='replace')
        i2b = self._id_to_bytes
        vsize = len(i2b)
        buf = bytearray()
        parts: List[str] = []
        extend_buf = buf.extend
        for idx in ids:
            if type(idx) is not int:
                raise TokenizerError(f"invalid id type: {type(idx).__name__}")
            if idx < 0 or idx >= vsize:
                raise TokenizerError(f"id out of range: {idx}")
            if idx == EOS:
                if stop_at_eos:
                    break
                if not skip_special:
                    parts.append(buf.decode("utf-8", errors="strict"))
                    buf.clear()
                    parts.append("<eos>")
                continue
            if idx == PAD:
                if not skip_special:
                    parts.append(buf.decode("utf-8", errors="strict"))
                    buf.clear()
                    parts.append("<pad>")
                continue
            if idx == UNK:
                if not skip_special:
                    if on_unk == "strict":
                        raise TokenizerError("UNK encountered under on_unk='strict'")
                    parts.append(buf.decode("utf-8", errors="strict"))
                    buf.clear()
                    parts.append("\ufffd")
                continue
            extend_buf(i2b[idx])
        if buf:
            parts.append(buf.decode("utf-8", errors="strict"))
        return "".join(parts)

    def decode_batch(self, batch_ids: Sequence[Sequence[int]], skip_special: bool = True, stop_at_eos: bool = True) -> List[str]:
        fn = self.decode
        return [fn(ids, skip_special=skip_special, stop_at_eos=stop_at_eos) for ids in batch_ids]

    def decode_bytes_batch(self, batch_ids: Sequence[Sequence[int]], skip_special: bool = True, stop_at_eos: bool = True) -> List[bytes]:
        fn = self.decode_bytes
        return [fn(ids, skip_special=skip_special, stop_at_eos=stop_at_eos) for ids in batch_ids]

    def validate(self) -> List[dict]:
        ok_sp = all(self._token_to_id.get(s) == i and (i < len(self._id_to_token) and self._id_to_token[i] == s) for i, s in enumerate(SPECIAL_TOKENS))
        ok_bij = len(self._token_to_id) == len(self._id_to_token)
        ok_bytes = (len(self._byte_ids) == 256) if self.config.unknown_policy == "byte_fallback" else True
        ok_cap = True if self.config.max_vocab_size is None else (len(self._id_to_token) <= self.config.max_vocab_size)
        return [
            {"code": "NRTF-V01", "status": "PASS" if ok_sp else "FAIL"},
            {"code": "NRTF-V02", "status": "PASS" if ok_bij else "FAIL"},
            {"code": "NRTF-V03", "status": "PASS" if ok_bytes else "FAIL"},
            {"code": "NRTF-V04_CAP", "status": "PASS" if ok_cap else "FAIL"},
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
                "subword_fallback": self.config.subword_fallback,
            },
            # Store canonical list instead of giant dict (smaller JSON disk footprint)
            "itos": self._id_to_token,
        }
        canon = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        payload["integrity"] = {"algo": "sha256", "value": hashlib.sha256(canon).hexdigest()}
        return payload

    def save(self, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=False), encoding="utf-8", newline="\n")

    @classmethod
    def load(cls, path: str | Path) -> "AwwCleanroomTokenizerV3":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("format") != FORMAT_NAME or data.get("version") != SNAPSHOT_VERSION:
            raise TokenizerError("unsupported v3 snapshot format/version")
        c_stat = data.get("canonical_status")
        if c_stat not in ("NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0", CANONICAL_STATUS):
            raise TokenizerError(f"disallowed or mismatched canonical_status: {c_stat!r}")
        integ = data.get("integrity", {})
        check_obj = {k: v for k, v in data.items() if k != "integrity"}
        exp = hashlib.sha256(json.dumps(check_obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
        if integ.get("value") != exp:
            raise TokenizerError("NRTF v3 snapshot integrity hash mismatch")
        cfg_d = data["config"]
        cfg = AwwTokenizerConfigV3(
            mode=cfg_d["mode"],
            min_freq=cfg_d["min_freq"],
            max_vocab_size=cfg_d["max_vocab_size"],
            unknown_policy=cfg_d["unknown_policy"],
            subword_fallback=cfg_d.get("subword_fallback", True),
        )
        tok = cls(config=cfg)
        itos = data["itos"]
        if len(set(itos)) != len(itos):
            raise TokenizerError("duplicate tokens in snapshot itos")
        tok._set_vocab({t: i for i, t in enumerate(itos)})
        v_fails = [f for f in tok.validate() if f["status"] != "PASS"]
        if v_fails:
            raise TokenizerError(f"snapshot failed validation invariants: {v_fails}")
        return tok
