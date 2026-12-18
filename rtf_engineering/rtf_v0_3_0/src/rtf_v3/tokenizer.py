"""RTF v0.3.0 (Phase 7 independent improvement candidate over Copy-3 RTF 0.2.1).

Strictly separated from `rtf` 0.2.1 (preserving original v0.2.1 untouched).
Retains the typed [T:<tag>, R:<role>, V:<value>] representation while resolving:
1. RTF-SER-01: kind='char' serialization/deserialization now persists char vocabulary & passes fresh load().
2. OOV & Vocabulary Bloat: kind='atoms_v3' supports frequency thresholding (min_freq=2) and deterministic
   UTF-8 byte fallback inside [T,R,V] (R:UTF8_BYTE + V:B_xx), eliminating <unk> collapse & singleton bloat.
3. Optional Raw Source Preservation: preserve_whitespace=True emits R:WHITESPACE + V:WS_<hex> spans so
   decode_source() performs 100% byte-identical reconstruction (explicitly tested byte-for-byte).
4. Improved Domain Lexer & CPU Throughput: precompiled multi-char operators (:=, **, //, <<, >>, etc.),
   scientific/hex/binary numeric literals, encode_batch/decode_batch, and cached lookups.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable, Sequence

__version__ = "0.3.0"

PAD = "<pad>"
UNK = "<unk>"
EOS = "<eos>"
SPECIALS = [PAD, UNK, EOS]

TAGS = {
    "python": "PYTHON",
    "java": "JAVA",
    "math": "MATH",
    "tool": "TOOL_CALL",
    "english": "ENGLISH",
}

EXTS = {
    ".py": "python", ".pyw": "python", ".pyi": "python",
    ".java": "java",
    ".tex": "math", ".math": "math",
    ".tool": "tool", ".tcall": "tool", ".functions": "tool",
    ".txt": "english", ".md": "english", ".csv": "english",
    ".json": "english", ".log": "english",
}

KEYWORDS = {
    "python": {
        "if": "CONDITIONAL_LOGIC", "elif": "CONDITIONAL_LOGIC", "else": "ELSE_BRANCH",
        "def": "FUNCTION_DECLARATION", "async": "FUNCTION_DECLARATION", "lambda": "FUNCTION_DECLARATION",
        "for": "LOOP_CONSTRUCT", "while": "LOOP_CONSTRUCT", "in": "RANGE_EXPRESSION",
        "class": "CLASS_DECLARATION", "import": "MODULE_IMPORT", "from": "MODULE_IMPORT",
        "return": "RETURN_STATEMENT", "yield": "RETURN_STATEMENT",
        "and": "BOOLEAN_OPERATOR", "or": "BOOLEAN_OPERATOR", "not": "BOOLEAN_OPERATOR",
        "True": "BOOLEAN_LITERAL", "False": "BOOLEAN_LITERAL", "None": "BOOLEAN_LITERAL",
        "print": "FUNCTION_CALL", "try": "EXCEPTION_HANDLING", "except": "EXCEPTION_HANDLING",
        "raise": "EXCEPTION_HANDLING", "with": "CONTEXT_MANAGER", "as": "MODULE_IMPORT",
    },
    "java": {
        "if": "CONDITIONAL_LOGIC", "else": "ELSE_BRANCH", "for": "LOOP_CONSTRUCT",
        "while": "LOOP_CONSTRUCT", "do": "LOOP_CONSTRUCT", "switch": "CONDITIONAL_LOGIC",
        "case": "CONDITIONAL_LOGIC", "class": "CLASS_DECLARATION", "interface": "CLASS_DECLARATION",
        "enum": "CLASS_DECLARATION", "record": "CLASS_DECLARATION", "new": "FUNCTION_CALL",
        "return": "RETURN_STATEMENT", "import": "MODULE_IMPORT", "=": "ASSIGNMENT_STATEMENT",
        "<": "RELATIONAL_OPERATOR", ">": "RELATIONAL_OPERATOR", "<=": "RELATIONAL_OPERATOR",
        ">=": "RELATIONAL_OPERATOR", "==": "RELATIONAL_OPERATOR", "!=": "RELATIONAL_OPERATOR",
        "+": "ARITHMETIC_OPERATOR", "-": "ARITHMETIC_OPERATOR", "*": "ARITHMETIC_OPERATOR",
        "/": "ARITHMETIC_OPERATOR", "%": "ARITHMETIC_OPERATOR", "&&": "BOOLEAN_OPERATOR",
        "||": "BOOLEAN_OPERATOR", "!": "BOOLEAN_OPERATOR", "true": "BOOLEAN_LITERAL",
        "false": "BOOLEAN_LITERAL", "println": "FUNCTION_CALL", "printf": "FUNCTION_CALL",
    },
    "math": {
        "=": "RELATIONAL_OPERATOR", "<": "RELATIONAL_OPERATOR", ">": "RELATIONAL_OPERATOR",
        "<=": "RELATIONAL_OPERATOR", ">=": "RELATIONAL_OPERATOR", "!=": "RELATIONAL_OPERATOR",
        "==": "RELATIONAL_OPERATOR", "+": "ARITHMETIC_OPERATOR", "-": "ARITHMETIC_OPERATOR",
        "*": "ARITHMETIC_OPERATOR", "/": "ARITHMETIC_OPERATOR", "^": "ARITHMETIC_OPERATOR",
        "%": "ARITHMETIC_OPERATOR",
    },
    "tool": {"function": "FUNCTION_NAME", "name": "FUNCTION_NAME", "arguments": "ARGUMENTS", "argument": "ARGUMENT_NAME"},
    "english": {
        "the": "DETERMINER", "a": "DETERMINER", "an": "DETERMINER", "this": "DETERMINER",
        "that": "DETERMINER", "these": "DETERMINER", "those": "DETERMINER",
        "is": "VERB_BE", "are": "VERB_BE", "was": "VERB_BE", "were": "VERB_BE", "be": "VERB_BE",
        "to": "INFINITIVE_PARTICLE", "of": "PREPOSITION", "in": "PREPOSITION", "on": "PREPOSITION",
        "at": "PREPOSITION", "for": "PREPOSITION", "with": "PREPOSITION", "by": "PREPOSITION",
        "from": "PREPOSITION", "and": "CONJUNCTION", "or": "CONJUNCTION", "but": "CONJUNCTION",
        "not": "NEGATION", "no": "NEGATION", "it": "PRONOUN", "he": "PRONOUN",
        "she": "PRONOUN", "we": "PRONOUN", "they": "PRONOUN", "you": "PRONOUN", "i": "PRONOUN",
    },
}

_WORD_FALLBACK = {"python": "VARIABLE_BINDING", "java": "VARIABLE_BINDING", "math": "VARIABLE_BINDING", "tool": "VARIABLE_BINDING", "english": "WORD"}

# Improved lexer capturing multi-char Python/code operators, scientific/hex numbers, and strings
_TOKEN_RE_V3 = re.compile(
    r"\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'"
    r"|0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+"
    r"|\d+(?:_\d+)*(?:\.\d+(?:_\d+)*)?(?:[eE][+-]?\d+)?"
    r"|[A-Za-z_][A-Za-z0-9_]*(?:'[A-Za-z0-9_]+)*"
    r"|\*\*=|//=|>>=|<<=|:=|==|!=|<=|>=|&&|\|\||\*\*|//|<<|>>|\+=|-=|\*=|/=|%=|&=|\|=|\^=|@=|->|::|<-|[^\s]"
)
_SPLIT_WS_RE = re.compile(r"(\s+)")
_WORD_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:'[A-Za-z0-9_]+)*")
_FLOAT_RE = re.compile(r"\d+(?:_\d+)*(?:\.\d+(?:_\d+)*)(?:[eE][+-]?\d+)?|\d+(?:[eE][+-]?\d+)")
_INT_RE = re.compile(r"0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|\d+(?:_\d+)*")
_SUBWORD_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z]|_|\d|\b)|[A-Z]?[a-z0-9]+|_+|[0-9]+")

_PY_HEAD_RE = re.compile(r"\bdef\s+\w+\s*\(|^\s*(?:import|from)\s+\w+|\bclass\s+\w+|\bself\.\w+", re.MULTILINE)
_JAVA_HEAD_RE = re.compile(r"\bpublic\s+(?:class|static)\b|System\.out\.print")
_MATH_HEAD_RE = re.compile(r"(?<![A-Za-z0-9_])\\?(?:gt|leq|times|sum|int)_?(?![A-Za-z0-9_])|=\s*[0-9()+\-*/^]")


def detect_domain_v3(text: str | dict, filename: str | None = None) -> str:
    if isinstance(text, dict):
        return "tool"
    if filename:
        ext = ("." + filename.rsplit(".", 1)[-1].lower()) if "." in filename else ""
        if ext in EXTS:
            return EXTS[ext]
    head = text[:8000]
    scores = {"python": 0, "java": 0, "math": 0, "tool": 0}
    if re.search(r'"?(?:function|arguments)"?\s*:', head):
        scores["tool"] = 2
    if _PY_HEAD_RE.search(head):
        scores["python"] += 3
    if _JAVA_HEAD_RE.search(head):
        scores["java"] += 4
    if _MATH_HEAD_RE.search(head):
        scores["math"] += 2
    best = max(scores.items(), key=lambda kv: (kv[1], -list(scores).index(kv[0])))
    return best[0] if best[1] > 0 else "english"


def tokenize_atoms_v3(
    text: str | dict,
    language: str | None = None,
    filename: str | None = None,
    preserve_whitespace: bool = False,
) -> tuple[str, list[tuple[str, str]]]:
    if isinstance(text, dict):
        calls = text if isinstance(text, list) else [text]
        atoms = []
        for c in calls:
            name = c.get("function") or c.get("name", "")
            atoms.append(("FUNCTION_NAME", str(name)))
            args = c.get("arguments", {})
            if isinstance(args, dict):
                for k, v in args.items():
                    atoms.append(("ARGUMENT_NAME", str(k)))
                    atoms.append(("ARGUMENT_VALUE", json.dumps(v) if not isinstance(v, str) else v))
        return "tool", atoms

    lang = language or detect_domain_v3(text, filename)
    if lang not in TAGS:
        lang = "english"
    table = KEYWORDS.get(lang, {})
    word_fb = _WORD_FALLBACK.get(lang, "VARIABLE_BINDING")
    math_tbl = KEYWORDS["math"]

    def classify_tok(token: str) -> str:
        c = table.get(token)
        if c is not None:
            return c
        if len(token) > 1 and token[0] in "\"'" and token[-1] == token[0]:
            return "STRING_LITERAL"
        if _FLOAT_RE.fullmatch(token):
            return "FLOAT_LITERAL"
        if _INT_RE.fullmatch(token):
            return "INTEGER_LITERAL"
        if _WORD_RE.fullmatch(token):
            return word_fb
        return math_tbl.get(token) or "DELIMITER"

    atoms_out: list[tuple[str, str]] = []
    if preserve_whitespace:
        # Iterate alternating text & whitespace spans preserving exact UTF-8 bytes
        pos = 0
        n = len(text)
        for m in _TOKEN_RE_V3.finditer(text):
            s, e = m.span()
            if s > pos:
                ws_hex = text[pos:s].encode("utf-8").hex()
                atoms_out.append(("WHITESPACE", f"WS_{ws_hex}"))
            tok = m.group(0)
            atoms_out.append((classify_tok(tok), tok))
            pos = e
        if pos < n:
            ws_hex = text[pos:n].encode("utf-8").hex()
            atoms_out.append(("WHITESPACE", f"WS_{ws_hex}"))
    else:
        for m in _TOKEN_RE_V3.finditer(text):
            tok = m.group(0)
            if tok.strip():
                atoms_out.append((classify_tok(tok), tok))
    return lang, atoms_out


class RTFTokenizerV3:
    """Improved RTF v0.3.0 keeping pure [T,R,V] triples while fixing RTF-SER-01, OOV, bloat & round-trip."""

    KINDS = ("atoms_v3", "atoms", "char")

    def __init__(
        self,
        kind: str = "atoms_v3",
        domains: Sequence[str] | None = None,
        min_freq: int = 2,
        max_vocab: int | None = None,
        byte_fallback: bool = True,
        preserve_whitespace: bool = True,
        split_subwords: bool = True,
    ) -> None:
        if kind not in self.KINDS:
            raise ValueError(f"kind must be one of {self.KINDS}")
        self._kind = kind
        self.domains = list(domains or ("python", "java", "math", "tool", "english"))
        self.min_freq = max(1, int(min_freq))
        self.max_vocab = max_vocab
        self.byte_fallback = bool(byte_fallback) if kind == "atoms_v3" else False
        self.preserve_whitespace = bool(preserve_whitespace) if kind == "atoms_v3" else False
        self.split_subwords = bool(split_subwords) if kind == "atoms_v3" else False
        self.stoi: dict[str, int] = {}
        self.itos: list[str] = []
        self._char_vocab: dict[str, int] = {}

    @property
    def kind(self) -> str:
        return self._kind

    @property
    def vocab_size(self) -> int:
        return len(self.itos)

    def _split_compound(self, value: str) -> list[str]:
        parts = _SUBWORD_RE.findall(value)
        if len(parts) > 1 and "".join(parts) == value:
            return parts
        return [value]

    def _expand_atom_pairs(self, concept: str, value: str) -> list[tuple[str, str]]:
        # Keep pure [T,R,V] pairs; optionally decompose compound identifiers while strictly preserving all chars
        if self.split_subwords and concept in ("VARIABLE_BINDING", "WORD") and ("_" in value or any(c.isupper() for c in value[1:])) and len(value) > 6:
            parts = self._split_compound(value)
            if len(parts) > 1:
                return [(concept if i == 0 else "SUBWORD_CONT", p) for i, p in enumerate(parts)]
        return [(concept, value)]

    def fit_texts(
        self,
        texts: Iterable[str | dict],
        languages: str | Sequence[str] | None = None,
        *,
        filenames: str | Sequence[str] | None = None,
    ) -> "RTFTokenizerV3":
        text_list = list(texts)
        if self._kind == "char":
            chars = sorted({ch for t in text_list if isinstance(t, str) for ch in t})
            self.itos = SPECIALS + chars
            self.stoi = {s: i for i, s in enumerate(self.itos)}
            self._char_vocab = dict(self.stoi)
            return self

        counts: dict[str, int] = {}
        always_keep: set[str] = set()
        for t_tag in TAGS.values():
            always_keep.add(f"T:{t_tag}")
        if self.byte_fallback:
            always_keep.add("R:UTF8_BYTE")
            for b in range(256):
                always_keep.add(f"V:B_{b:02x}")
        if self.preserve_whitespace:
            always_keep.add("R:WHITESPACE")
            for ws in (" ", "\n", "    ", "  ", "\t", "\r\n"):
                always_keep.add(f"V:WS_{ws.encode('utf-8').hex()}")

        for idx, item in enumerate(text_list):
            if not isinstance(item, (str, dict)):
                raise TypeError("items must be str or tool-call dict")
            fn = filenames if isinstance(filenames, str) else (filenames[idx] if isinstance(filenames, (list, tuple)) and idx < len(filenames) else None)
            lh = languages if isinstance(languages, str) else (languages[idx] if isinstance(languages, (list, tuple)) and idx < len(languages) else None)
            lang, raw_atoms = tokenize_atoms_v3(item, lh, fn, preserve_whitespace=self.preserve_whitespace)
            t_sym = f"T:{TAGS.get(lang, 'ENGLISH')}"
            counts[t_sym] = counts.get(t_sym, 0) + 1
            for concept, val in raw_atoms:
                for c2, v2 in self._expand_atom_pairs(concept, val):
                    r_sym = f"R:{c2}"
                    v_sym = f"V:{v2}"
                    counts[r_sym] = counts.get(r_sym, 0) + 1
                    counts[v_sym] = counts.get(v_sym, 0) + 1
                    if c2 in ("DELIMITER", "WHITESPACE") or r_sym.startswith("R:"):
                        always_keep.add(r_sym)

        # Keep structural T:/R:, always_keep (bytes & core WS), plus frequency-qualified V: symbols
        kept = set(always_keep)
        # Preserve deterministic ordering: specials, always_keep sorted, then frequent remaining symbols
        v_candidates = [
            (sym, cnt)
            for sym, cnt in counts.items()
            if sym not in kept and sym not in SPECIALS and (self._kind == "atoms" or cnt >= self.min_freq or sym.startswith(("T:", "R:")))
        ]
        v_candidates.sort(key=lambda kv: (-kv[1], kv[0]))
        if self.max_vocab is not None:
            budget = max(0, self.max_vocab - len(SPECIALS) - len(kept))
            v_candidates = v_candidates[:budget]

        ordered = list(SPECIALS) + sorted(kept - set(SPECIALS)) + [s for s, _ in v_candidates]
        self.itos = ordered
        self.stoi = {s: i for i, s in enumerate(ordered)}
        return self

    def encode_text(self, text: str | dict, language: str | None = None, *, filename: str | None = None) -> list[int]:
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        if self._kind == "char":
            if not isinstance(text, str):
                raise TypeError("char mode requires str input")
            stoi = self.stoi
            unk = stoi[UNK]
            return [stoi.get(ch, unk) for ch in text] + [stoi[EOS]]

        stoi = self.stoi
        unk = stoi[UNK]
        lang, raw_atoms = tokenize_atoms_v3(text, language, filename, preserve_whitespace=self.preserve_whitespace)
        if lang not in self.domains:
            lang = "english"
        out = [stoi.get(f"T:{TAGS[lang]}", unk)]
        r_byte_id = stoi.get("R:UTF8_BYTE", unk)

        def emit_pair(c_sym: str, v_sym_raw: str) -> None:
            r_id = stoi.get(f"R:{c_sym}")
            v_id = stoi.get(f"V:{v_sym_raw}")
            if r_id is not None and v_id is not None:
                out.append(r_id)
                out.append(v_id)
                return
            # Subword fallback when compound atom was unseen as a whole
            if self.split_subwords and c_sym in ("VARIABLE_BINDING", "WORD") and len(v_sym_raw) > 4:
                subparts = self._split_compound(v_sym_raw)
                if len(subparts) > 1:
                    for i, sp in enumerate(subparts):
                        emit_pair(c_sym if i == 0 else "SUBWORD_CONT", sp)
                    return
            if self.byte_fallback:
                raw_bytes = bytes.fromhex(v_sym_raw[3:]) if (c_sym == "WHITESPACE" and v_sym_raw.startswith("WS_")) else v_sym_raw.encode("utf-8")
                for b in raw_bytes:
                    out.append(r_byte_id)
                    out.append(stoi[f"V:B_{b:02x}"])
            else:
                out.append(r_id if r_id is not None else unk)
                out.append(unk)

        for concept, val in raw_atoms:
            # Prefer atomic match when frequent whole atom is already in vocab; decompose on miss/subword policy
            if self.split_subwords == "always":
                for c2, v2 in self._expand_atom_pairs(concept, val):
                    emit_pair(c2, v2)
            else:
                emit_pair(concept, val)
        out.append(stoi[EOS])
        return out

    def encode_batch(self, texts: Sequence[str | dict]) -> list[list[int]]:
        return [self.encode_text(t) for t in texts]

    def decode(self, ids: Sequence[int]) -> list[str]:
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        itos = self.itos
        n = len(itos)
        return [itos[i] if 0 <= i < n else UNK for i in ids]

    def decode_source(self, ids: Sequence[int]) -> str:
        """Reconstruct exact raw text when fitted with preserve_whitespace=True & byte_fallback=True."""
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        if self._kind == "char":
            return "".join(self.itos[i] for i in ids if 0 <= i < len(self.itos) and self.itos[i] not in SPECIALS)

        syms = [s for s in self.decode(ids) if s not in (PAD, EOS)]
        if syms and syms[0].startswith("T:"):
            syms = syms[1:]
        chunks: list[bytes] = []
        byte_buf = bytearray()
        for i in range(0, len(syms) - 1, 2):
            rs, vs = syms[i], syms[i + 1]
            if rs == "R:UTF8_BYTE" and vs.startswith("V:B_"):
                byte_buf.append(int(vs[4:], 16))
            elif rs == "R:WHITESPACE" and vs.startswith("V:WS_"):
                if byte_buf:
                    chunks.append(bytes(byte_buf))
                    byte_buf.clear()
                chunks.append(bytes.fromhex(vs[5:]))
            elif vs.startswith("V:"):
                if byte_buf:
                    chunks.append(bytes(byte_buf))
                    byte_buf.clear()
                chunks.append(vs[2:].encode("utf-8"))
        if byte_buf:
            chunks.append(bytes(byte_buf))
        return b"".join(chunks).decode("utf-8", errors="strict")

    def decode_batch(self, batch_ids: Sequence[Sequence[int]]) -> list[str]:
        if self.preserve_whitespace or self._kind == "char":
            return [self.decode_source(ids) for ids in batch_ids]
        return [" ".join(self.decode(ids)) for ids in batch_ids]

    def validate(self) -> list[dict]:
        findings = []
        present = {s for s in SPECIALS if s in self.stoi and s in self.itos}
        findings.append({"code": "V01", "status": "PASS" if len(present) == 3 else "FAIL"})
        contig = all(self.stoi[s] == i and self.itos[i] == s for i, s in enumerate(self.itos))
        findings.append({"code": "V02", "status": "PASS" if contig else "FAIL"})
        findings.append({"code": "V03", "status": "PASS" if len(self.stoi) == len(self.itos) else "FAIL"})
        if self._kind in ("atoms", "atoms_v3"):
            bad = [s for s in self.itos if not (s.startswith(("T:", "R:", "V:")) or s in SPECIALS)]
            findings.append({"code": "V04", "status": "PASS" if not bad else "FAIL"})
        return findings

    def to_dict(self) -> dict:
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        payload = {
            "format": "rtf-tokenizer-snapshot",
            "format_version": 3,
            "package_version": __version__,
            "kind": self._kind,
            "domains": self.domains,
            "config": {
                "min_freq": self.min_freq,
                "max_vocab": self.max_vocab,
                "byte_fallback": self.byte_fallback,
                "preserve_whitespace": self.preserve_whitespace,
                "split_subwords": self.split_subwords,
            },
            "stoi": self.stoi,
            "itos": self.itos,
        }
        canon = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        payload["sha256"] = hashlib.sha256(canon).hexdigest()
        return payload

    def save(self, path: str | Path) -> str:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), ensure_ascii=False), encoding="utf-8", newline="\n")
        return str(p)

    @classmethod
    def load(cls, path: str | Path) -> "RTFTokenizerV3":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        # Verify integrity if present
        if "sha256" in data:
            exp = data["sha256"]
            check_obj = {k: v for k, v in data.items() if k != "sha256"}
            got = hashlib.sha256(json.dumps(check_obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
            if exp != got:
                raise ValueError("RTF snapshot SHA-256 mismatch!")
        cfg = data.get("config", {})
        tok = cls(
            kind=data["kind"],
            domains=data.get("domains"),
            min_freq=cfg.get("min_freq", 1),
            max_vocab=cfg.get("max_vocab"),
            byte_fallback=cfg.get("byte_fallback", False),
            preserve_whitespace=cfg.get("preserve_whitespace", False),
            split_subwords=cfg.get("split_subwords", False),
        )
        tok.stoi = dict(data["stoi"])
        tok.itos = list(data["itos"])
        if tok._kind == "char":
            tok._char_vocab = dict(tok.stoi)
        return tok
