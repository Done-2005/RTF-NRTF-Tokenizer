from __future__ import annotations

import hashlib
import json
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

SPECIAL_TOKENS = ["<pad>", "<unk>", "<eos>"]
PAD, UNK, EOS = 0, 1, 2
SUPPORTED_UNKNOWN_POLICIES = {"unk", "error"}
SNAPSHOT_VERSION = 1
FORMAT_NAME = "nrtf-aww-cleanroom-snapshot"


class TokenizerError(ValueError):
    pass


@dataclass(frozen=True)
class AwwTokenizerConfig:
    unknown_policy: str = "unk"
    normalization: str = "NFC"

    def validate(self) -> None:
        if self.unknown_policy not in SUPPORTED_UNKNOWN_POLICIES:
            raise TokenizerError(f"unsupported unknown_policy: {self.unknown_policy!r}")
        if self.normalization != "NFC":
            raise TokenizerError(f"unsupported normalization: {self.normalization!r}")


class AwwCleanroomTokenizer:
    """Atomic Whole-Word tokenizer (clean-room prototype)."""

    def __init__(self, config: AwwTokenizerConfig | None = None):
        self.config = config or AwwTokenizerConfig()
        self.config.validate()
        self._token_to_id: Dict[str, int] = {}
        self._id_to_token: Dict[int, str] = {}
        self._fitted = False

    @property
    def token_to_id(self) -> Dict[str, int]:
        return dict(self._token_to_id)

    @property
    def id_to_token(self) -> Dict[int, str]:
        return dict(self._id_to_token)

    @property
    def vocab_size(self) -> int:
        return len(self._token_to_id)

    @staticmethod
    def normalize(text: str) -> str:
        if not isinstance(text, str):
            raise TokenizerError("text must be str")
        return unicodedata.normalize("NFC", text)

    @staticmethod
    def _split_words(normalized: str) -> List[str]:
        # Explicit whitespace-delimited contract.
        return normalized.split()

    def fit(self, texts: Iterable[str]) -> "AwwCleanroomTokenizer":
        words = set()
        for t in texts:
            norm = self.normalize(t)
            for w in self._split_words(norm):
                if w not in SPECIAL_TOKENS:
                    words.add(w)
        token_to_id: Dict[str, int] = {tok: i for i, tok in enumerate(SPECIAL_TOKENS)}
        for i, w in enumerate(sorted(words), start=len(SPECIAL_TOKENS)):
            token_to_id[w] = i
        self._set_vocab(token_to_id)
        self._fitted = True
        return self

    def _set_vocab(self, token_to_id: Dict[str, int]) -> None:
        self._validate_vocab(token_to_id)
        self._token_to_id = dict(token_to_id)
        self._id_to_token = {i: t for t, i in token_to_id.items()}
        self._fitted = True

    @staticmethod
    def _validate_vocab(token_to_id: Dict[str, int]) -> None:
        if not isinstance(token_to_id, dict) or not token_to_id:
            raise TokenizerError("vocab must be a non-empty dict")
        seen_ids = set()
        for tok, idx in token_to_id.items():
            if not isinstance(tok, str) or not tok:
                raise TokenizerError("vocab tokens must be non-empty strings")
            if not isinstance(idx, int) or isinstance(idx, bool):
                raise TokenizerError("vocab ids must be ints")
            if idx < 0:
                raise TokenizerError("vocab ids must be non-negative")
            if idx in seen_ids:
                raise TokenizerError("vocab ids must be unique")
            seen_ids.add(idx)
        for i, tok in enumerate(SPECIAL_TOKENS):
            if token_to_id.get(tok) != i:
                raise TokenizerError(f"special token {tok!r} must map to {i}")
        expected = set(range(len(token_to_id)))
        if seen_ids != expected:
            raise TokenizerError("vocab ids must be contiguous from 0")

    def encode(self, text: str, add_eos: bool = True) -> List[int]:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        norm = self.normalize(text)
        ids: List[int] = []
        for w in self._split_words(norm):
            if w in self._token_to_id:
                ids.append(self._token_to_id[w])
            elif self.config.unknown_policy == "unk":
                ids.append(UNK)
            else:
                raise TokenizerError(f"unknown token under error policy: {w!r}")
        if add_eos:
            ids.append(EOS)
        return ids

    def decode(self, ids: Sequence[int], skip_special: bool = True, stop_at_eos: bool = True) -> str:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        if isinstance(ids, (str, bytes)) or not isinstance(ids, Sequence):
            raise TokenizerError("ids must be a sequence of ints")
        out: List[str] = []
        for idx in ids:
            if not isinstance(idx, int) or isinstance(idx, bool):
                raise TokenizerError(f"invalid id type: {type(idx).__name__}")
            if idx < 0 or idx >= self.vocab_size:
                raise TokenizerError(f"id out of range: {idx}")
            tok = self._id_to_token[idx]
            if tok == "<eos>" and stop_at_eos:
                break
            if skip_special and tok in SPECIAL_TOKENS:
                continue
            out.append(tok)
        return " ".join(out)

    def to_dict(self) -> dict:
        if not self._fitted:
            raise TokenizerError("tokenizer is not fitted")
        payload = {
            "format": FORMAT_NAME,
            "version": SNAPSHOT_VERSION,
            "config": {
                "unknown_policy": self.config.unknown_policy,
                "normalization": self.config.normalization,
            },
            "vocab": self._token_to_id,
        }
        payload["integrity"] = self._integrity(payload)
        return payload

    @staticmethod
    def _integrity(payload: dict) -> dict:
        canon = json.dumps(
            {k: payload[k] for k in ["format", "version", "config", "vocab"]},
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        return {"algo": "sha256", "value": hashlib.sha256(canon).hexdigest()}

    def save(self, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        data = json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=False, indent=2)
        p.write_text(data, encoding="utf-8", newline="\n")

    @classmethod
    def from_dict(cls, payload: dict) -> "AwwCleanroomTokenizer":
        if not isinstance(payload, dict):
            raise TokenizerError("payload must be dict")
        required = {"format", "version", "config", "vocab", "integrity"}
        missing = required - set(payload.keys())
        if missing:
            raise TokenizerError(f"missing fields: {sorted(missing)}")
        if payload["format"] != FORMAT_NAME:
            raise TokenizerError("unsupported format")
        if payload["version"] != SNAPSHOT_VERSION:
            raise TokenizerError("unsupported version")
        cfg = payload["config"]
        if not isinstance(cfg, dict):
            raise TokenizerError("config must be dict")
        config = AwwTokenizerConfig(
            unknown_policy=cfg.get("unknown_policy"),
            normalization=cfg.get("normalization"),
        )
        config.validate()
        integrity = payload["integrity"]
        if not isinstance(integrity, dict) or integrity.get("algo") != "sha256":
            raise TokenizerError("invalid integrity metadata")
        expected = cls._integrity(payload)["value"]
        if integrity.get("value") != expected:
            raise TokenizerError("integrity hash mismatch")
        tok = cls(config=config)
        tok._set_vocab(payload["vocab"])
        return tok

    @classmethod
    def load(cls, path: str | Path) -> "AwwCleanroomTokenizer":
        p = Path(path)
        try:
            payload = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            raise TokenizerError(f"failed to load snapshot: {e}") from e
        return cls.from_dict(payload)
