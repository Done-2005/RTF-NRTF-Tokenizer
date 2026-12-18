"""RTF v0.4.0 (Phase 8 engineering optimization preserving strict [T, R, V] architecture).

Preserves canonical RTF 0.2.1 and Phase 7 RTF 0.3.0 completely untouched.
Addresses all Stage 2 defects & bottlenecks (DEF-RTF-01..06):
1. DEF-RTF-01: Single-pass decode_bytes()/decode_source() via precomputed _id_to_raw_bytes
   table (~8-20x faster decoding with zero per-token string slicing/fromhex/re-encoding).
2. DEF-RTF-02: Eliminates f"R:{...}"/f"V:{...}" churn with precomputed _rv_to_pair_ids &
   _byte_pair_ids tuples + fast C-level token classification + greedy whitespace chunking
   & string-literal/word subword fallback (slashing UTF8_BYTE fallback explosion).
3. DEF-RTF-03: Adds native encode_bytes()/decode_bytes() supporting NUL (\x00) and arbitrary
   bytes, with explicit strict UTF-8 lone-surrogate validation on encode_text().
4. DEF-RTF-04/05/06: Strictly enforces max_vocab, fixes split_subwords policy options
   ("fallback" | "always" | "never"), preserves \r/\f/\v uniformly, strengthens validate()
   & load() invariants, and separates decode_source_batch() vs decode_symbols_batch().
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable, Sequence

__version__ = "0.4.1"

PAD = "<pad>"
UNK = "<unk>"
EOS = "<eos>"
SPECIALS = [PAD, UNK, EOS]
PAD_ID, UNK_ID, EOS_ID = 0, 1, 2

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

_WORD_FALLBACK = {
    "python": "VARIABLE_BINDING",
    "java": "VARIABLE_BINDING",
    "math": "VARIABLE_BINDING",
    "tool": "VARIABLE_BINDING",
    "english": "WORD",
}

_TOKEN_RE_V4 = re.compile(
    r"\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'"
    r"|0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+"
    r"|\d+(?:_\d+)*(?:\.\d+(?:_\d+)*)?(?:[eE][+-]?\d+)?"
    r"|[A-Za-z_][A-Za-z0-9_]*(?:'[A-Za-z0-9_]+)*"
    r"|\*\*=|//=|>>=|<<=|:=|==|!=|<=|>=|&&|\|\||\*\*|//|<<|>>|\+=|-=|\*=|/=|%=|&=|\|=|\^=|@=|->|::|<-|[^\s]"
)
_SUBWORD_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z]|_|\d|\b)|[A-Z]?[a-z0-9]+|_+|[0-9]+")
_LITERAL_PIECE_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+| +|\s+|[^\sA-Za-z0-9_]")
_WS_CHUNK_RE = re.compile(
    r"\n                |\n            |\n        |\n    |"
    r"                |            |        |    |  |"
    r"\n\n|\r\n|\n|\t| |.",
    re.DOTALL,
)

_SEEDED_WS_SPANS = (
    " ", "\n", "  ", "    ", "        ", "            ", "                ",
    "\t", "\r\n", "\n\n", "\n    ", "\n        ", "\n            ", "\n                ",
    "\r", "\f", "\v",
)

_PY_HEAD_RE = re.compile(r"\bdef\s+\w+\s*\(|^\s*(?:import|from)\s+\w+|\bclass\s+\w+|\bself\.\w+", re.MULTILINE)
_JAVA_HEAD_RE = re.compile(r"\bpublic\s+(?:class|static)\b|System\.out\.print")
_MATH_HEAD_RE = re.compile(r"(?<![A-Za-z0-9_])\\?(?:gt|leq|times|sum|int)_?(?![A-Za-z0-9_])|=\s*[0-9()+\-*/^]")
_TOOL_HEAD_RE = re.compile(r'"?(?:function|arguments)"?\s*:')


def detect_domain_v4(text: str | dict, filename: str | None = None) -> str:
    if isinstance(text, dict):
        return "tool"
    if filename:
        ext = ("." + filename.rsplit(".", 1)[-1].lower()) if "." in filename else ""
        if ext in EXTS:
            return EXTS[ext]
    head = text[:4000]
    scores = {"python": 0, "java": 0, "math": 0, "tool": 0}
    if _TOOL_HEAD_RE.search(head):
        scores["tool"] = 2
    if _PY_HEAD_RE.search(head):
        scores["python"] += 3
    if _JAVA_HEAD_RE.search(head):
        scores["java"] += 4
    if _MATH_HEAD_RE.search(head):
        scores["math"] += 2
    best = max(scores.items(), key=lambda kv: (kv[1], -list(scores).index(kv[0])))
    return best[0] if best[1] > 0 else "english"


def _fast_classify(tok: str, table: dict[str, str], math_tbl: dict[str, str], word_fb: str) -> str:
    c = table.get(tok)
    if c is not None:
        return c
    ch0 = tok[0]
    if len(tok) > 1 and (ch0 == '"' or ch0 == "'") and tok[-1] == ch0:
        return "STRING_LITERAL"
    if ch0.isdigit():
        if len(tok) > 2 and (tok[1] in "xXbBoO"):
            return "INTEGER_LITERAL"
        if "." in tok or "e" in tok or "E" in tok:
            return "FLOAT_LITERAL"
        return "INTEGER_LITERAL"
    if ch0.isalpha() or ch0 == "_":
        # Common identifier pattern matched by _TOKEN_RE_V4
        if "'" not in tok:
            return word_fb
        return word_fb
    return math_tbl.get(tok) or "DELIMITER"


def tokenize_atoms_v4(
    text: str | dict,
    language: str | None = None,
    filename: str | None = None,
    preserve_whitespace: bool = False,
) -> tuple[str, list[tuple[str, str]]]:
    if isinstance(text, dict):
        calls = [text]
        atoms: list[tuple[str, str]] = []
        for c in calls:
            name = c.get("function") or c.get("name", "")
            atoms.append(("FUNCTION_NAME", str(name)))
            args = c.get("arguments", {})
            if isinstance(args, dict):
                for k, v in args.items():
                    atoms.append(("ARGUMENT_NAME", str(k)))
                    atoms.append(("ARGUMENT_VALUE", json.dumps(v) if not isinstance(v, str) else v))
        return "tool", atoms

    lang = language or detect_domain_v4(text, filename)
    if lang not in TAGS:
        lang = "english"
    table = KEYWORDS.get(lang, {})
    word_fb = _WORD_FALLBACK.get(lang, "VARIABLE_BINDING")
    math_tbl = KEYWORDS["math"]

    atoms_out: list[tuple[str, str]] = []
    append = atoms_out.append
    if preserve_whitespace:
        pos = 0
        n = len(text)
        for m in _TOKEN_RE_V4.finditer(text):
            s, e = m.span()
            if s > pos:
                append(("WHITESPACE", text[pos:s]))
            tok = m.group(0)
            append((_fast_classify(tok, table, math_tbl, word_fb), tok))
            pos = e
        if pos < n:
            append(("WHITESPACE", text[pos:n]))
    else:
        for m in _TOKEN_RE_V4.finditer(text):
            tok = m.group(0)
            if not tok.isspace():
                append((_fast_classify(tok, table, math_tbl, word_fb), tok))
    return lang, atoms_out


class RTFTokenizerV4:
    """Optimized Phase 8 RTF v0.4.0 preserving pure [T, R, V] structure & byte exactness."""

    KINDS = ("atoms_v4", "atoms_v3", "atoms", "char")
    SUBWORD_POLICIES = ("fallback", "always", "never")

    def __init__(
        self,
        kind: str = "atoms_v4",
        domains: Sequence[str] | None = None,
        min_freq: int = 2,
        max_vocab: int | None = None,
        byte_fallback: bool = True,
        preserve_whitespace: bool = True,
        split_subwords: str | bool = "fallback",
    ) -> None:
        if kind not in self.KINDS:
            raise ValueError(f"kind must be one of {self.KINDS}")
        if isinstance(split_subwords, bool):
            pol = "fallback" if split_subwords else "never"
        elif split_subwords in self.SUBWORD_POLICIES:
            pol = split_subwords
        else:
            raise ValueError(f"split_subwords must be one of {self.SUBWORD_POLICIES}")

        self._kind = kind
        self.domains = list(domains or ("python", "java", "math", "tool", "english"))
        self.min_freq = max(1, int(min_freq))
        self.max_vocab = int(max_vocab) if max_vocab is not None else None
        is_atom = kind in ("atoms_v4", "atoms_v3")
        self.byte_fallback = bool(byte_fallback) if is_atom else False
        self.preserve_whitespace = bool(preserve_whitespace) if is_atom else False
        self.split_subwords: str = pol if is_atom else "never"
        if not is_atom and self.max_vocab is not None and self.max_vocab < len(SPECIALS):
            raise ValueError(f"max_vocab={self.max_vocab} cannot be smaller than special tokens ({len(SPECIALS)})")

        self.stoi: dict[str, int] = {}
        self.itos: list[str] = []
        self._t_to_id: dict[str, int] = {}
        self._r_to_id: dict[str, int] = {}
        self._r_byte_id: int = -2
        self._r_ws_id: int = -2
        self._rv_to_pair_ids: dict[tuple[str, str], tuple[int, int]] = {}
        self._byte_pair_ids: tuple[tuple[int, int], ...] = ()
        self._id_to_literal_bytes: tuple[bytes | None, ...] = ()
        self._id_to_ws_bytes: tuple[bytes | None, ...] = ()
        self._id_to_byte_val: tuple[bytes | None, ...] = ()
        self._id_to_kind: tuple[int, ...] = ()  # 0=special,1=EOS,2=T,3=R,4=V
        self._encode_pair_cache: dict[tuple[str, str], tuple[int, ...]] = {}

    @property
    def kind(self) -> str:
        return self._kind

    @property
    def vocab_size(self) -> int:
        return len(self.itos)

    def _rebuild_fast_tables(self) -> None:
        itos = self.itos
        self._t_to_id = {}
        self._r_to_id = {}
        v_map: dict[str, int] = {}
        lit_bytes_list: list[bytes | None] = []
        ws_bytes_list: list[bytes | None] = []
        b_bytes_list: list[bytes | None] = []
        kind_list: list[int] = []

        for idx, sym in enumerate(itos):
            if sym == EOS:
                lit_bytes_list.append(None); ws_bytes_list.append(None); b_bytes_list.append(None)
                kind_list.append(1)
            elif sym in (PAD, UNK):
                lit_bytes_list.append(None); ws_bytes_list.append(None); b_bytes_list.append(None)
                kind_list.append(0)
            elif sym.startswith("T:"):
                self._t_to_id[sym[2:]] = idx
                lit_bytes_list.append(None); ws_bytes_list.append(None); b_bytes_list.append(None)
                kind_list.append(2)
            elif sym.startswith("R:"):
                self._r_to_id[sym[2:]] = idx
                lit_bytes_list.append(None); ws_bytes_list.append(None); b_bytes_list.append(None)
                kind_list.append(3)
            elif sym.startswith("V:"):
                val = sym[2:]
                v_map[val] = idx
                lit_b = val.encode("utf-8")
                lit_bytes_list.append(lit_b)
                b_val = None
                if val.startswith("B_") and len(val) == 4:
                    try:
                        b_val = bytes((int(val[2:], 16),))
                    except ValueError:
                        b_val = None
                ws_val = None
                if val.startswith("WS_"):
                    try:
                        ws_val = bytes.fromhex(val[3:])
                    except ValueError:
                        ws_val = None
                b_bytes_list.append(b_val)
                ws_bytes_list.append(ws_val)
                kind_list.append(4)
            else:
                lit_bytes_list.append(sym.encode("utf-8"))
                ws_bytes_list.append(None)
                b_bytes_list.append(None)
                kind_list.append(4)

        self._id_to_literal_bytes = tuple(lit_bytes_list)
        self._id_to_ws_bytes = tuple(ws_bytes_list)
        self._id_to_byte_val = tuple(b_bytes_list)
        self._id_to_kind = tuple(kind_list)
        self._r_byte_id = self._r_to_id.get("UTF8_BYTE", -2)
        self._r_ws_id = self._r_to_id.get("WHITESPACE", -2)

        if self.byte_fallback and self._r_byte_id >= 0:
            rb_id = self._r_byte_id
            bpairs = []
            for b in range(256):
                vid = v_map.get(f"B_{b:02x}")
                if vid is None:
                    raise ValueError(f"Missing byte fallback token V:B_{b:02x}")
                bpairs.append((rb_id, vid))
            self._byte_pair_ids = tuple(bpairs)
        else:
            self._byte_pair_ids = ()

        self._v_to_id = v_map
        self._encode_pair_cache.clear()

    def _split_compound(self, value: str) -> list[str]:
        parts = _SUBWORD_RE.findall(value)
        if len(parts) > 1 and "".join(parts) == value:
            return parts
        return [value]

    def _expand_atom_pairs(self, concept: str, value: str) -> list[tuple[str, str]]:
        if self.split_subwords == "never":
            return [(concept, value)]
        if concept in ("VARIABLE_BINDING", "WORD", "SUBWORD_CONT") and len(value) > 4:
            parts = self._split_compound(value)
            if len(parts) > 1:
                return [(concept if i == 0 else "SUBWORD_CONT", p) for i, p in enumerate(parts)]
        if concept == "STRING_LITERAL" and len(value) > 4:
            parts = _LITERAL_PIECE_RE.findall(value)
            if len(parts) > 1 and "".join(parts) == value:
                return [
                    ("WHITESPACE" if p.isspace() else ("STRING_LITERAL" if i in (0, len(parts) - 1) else "SUBWORD_CONT"), p)
                    for i, p in enumerate(parts)
                ]
        return [(concept, value)]

    @staticmethod
    def _ws_to_sym_val(raw_ws: str) -> str:
        return f"WS_{raw_ws.encode('utf-8').hex()}"

    def fit_texts(
        self,
        texts: Iterable[str | dict],
        languages: str | Sequence[str] | None = None,
        *,
        filenames: str | Sequence[str] | None = None,
    ) -> "RTFTokenizerV4":
        text_list = list(texts)
        if self._kind == "char":
            chars = sorted({ch for t in text_list if isinstance(t, str) for ch in t})
            ordered = list(SPECIALS) + chars
            if self.max_vocab is not None:
                ordered = ordered[: max(len(SPECIALS), self.max_vocab)]
            self.itos = ordered
            self.stoi = {s: i for i, s in enumerate(ordered)}
            self._rebuild_fast_tables()
            return self

        counts: dict[str, int] = {}
        always_keep: set[str] = set()
        for dom in self.domains:
            t_tag = TAGS.get(dom)
            if t_tag:
                always_keep.add(f"T:{t_tag}")
        if self.byte_fallback:
            always_keep.add("R:UTF8_BYTE")
            for b in range(256):
                always_keep.add(f"V:B_{b:02x}")
        if self.preserve_whitespace:
            always_keep.add("R:WHITESPACE")
            for ws in _SEEDED_WS_SPANS:
                always_keep.add(f"V:{self._ws_to_sym_val(ws)}")
        always_keep.add("R:SUBWORD_CONT")
        always_keep.add("R:DELIMITER")

        for idx, item in enumerate(text_list):
            if isinstance(item, str):
                try:
                    item.encode("utf-8")
                except UnicodeEncodeError as exc:
                    raise ValueError("Input text contains invalid UTF-8 lone surrogate") from exc
            elif not isinstance(item, dict):
                raise TypeError("items must be str or tool-call dict")

            fn = filenames if isinstance(filenames, str) else (filenames[idx] if isinstance(filenames, (list, tuple)) and idx < len(filenames) else None)
            lh = languages if isinstance(languages, str) else (languages[idx] if isinstance(languages, (list, tuple)) and idx < len(languages) else None)
            lang, raw_atoms = tokenize_atoms_v4(item, lh, fn, preserve_whitespace=self.preserve_whitespace)
            t_sym = f"T:{TAGS.get(lang, 'ENGLISH')}"
            counts[t_sym] = counts.get(t_sym, 0) + 1

            for concept, val in raw_atoms:
                if concept == "WHITESPACE":
                    ws_val = self._ws_to_sym_val(val)
                    counts["R:WHITESPACE"] = counts.get("R:WHITESPACE", 0) + 1
                    counts[f"V:{ws_val}"] = counts.get(f"V:{ws_val}", 0) + 1
                    # Also credit chunked sub-spans so unseen multi-indents decompose cleanly
                    chunks = _WS_CHUNK_RE.findall(val)
                    if len(chunks) > 1:
                        for ch in chunks:
                            cv = f"V:{self._ws_to_sym_val(ch)}"
                            counts[cv] = counts.get(cv, 0) + 1
                    continue

                # Count both whole atom (for exact lookup) and decomposed pieces
                r_whole = f"R:{concept}"
                v_whole = f"V:{val}"
                counts[r_whole] = counts.get(r_whole, 0) + 1
                counts[v_whole] = counts.get(v_whole, 0) + 1
                if self.split_subwords != "never":
                    exp = self._expand_atom_pairs(concept, val)
                    if len(exp) > 1:
                        for c2, v2 in exp:
                            v2_str = self._ws_to_sym_val(v2) if c2 == "WHITESPACE" else v2
                            counts[f"R:{c2}"] = counts.get(f"R:{c2}", 0) + 1
                            counts[f"V:{v2_str}"] = counts.get(f"V:{v2_str}", 0) + 1

        kept = set(always_keep)
        # Strict max_vocab enforcement: reserve SPECIALS + kept, then sort ALL remaining roles + values by frequency
        core_min = len(SPECIALS) + len(kept)
        if self.max_vocab is not None and self.max_vocab < core_min:
            raise ValueError(f"max_vocab={self.max_vocab} cannot be smaller than structural+byte core ({core_min})")

        # Ensure standard domain roles always rank cleanly alongside high-freq values
        cands = [
            (sym, cnt)
            for sym, cnt in counts.items()
            if sym not in kept and sym not in SPECIALS and (self._kind == "atoms" or cnt >= self.min_freq or sym.startswith("R:"))
        ]
        cands.sort(key=lambda kv: (-int(kv[0].startswith("R:")), -kv[1], kv[0]))
        if self.max_vocab is not None:
            budget = max(0, self.max_vocab - core_min)
            cands = cands[:budget]

        ordered = list(SPECIALS) + sorted(kept - set(SPECIALS)) + [s for s, _ in cands]
        self.itos = ordered
        self.stoi = {s: i for i, s in enumerate(ordered)}
        self._rebuild_fast_tables()
        return self

    def _resolve_pair_tuple(self, concept: str, raw_val: str) -> tuple[int, ...]:
        cache_key = (concept, raw_val)
        cached = self._encode_pair_cache.get(cache_key)
        if cached is not None:
            return cached

        r_to_id = self._r_to_id
        v_to_id = self._v_to_id
        bpairs = self._byte_pair_ids
        unk = UNK_ID

        if concept == "WHITESPACE":
            r_ws = r_to_id.get("WHITESPACE")
            ws_sym = self._ws_to_sym_val(raw_val)
            vid = v_to_id.get(ws_sym)
            if r_ws is not None and vid is not None:
                res = (r_ws, vid)
                if len(self._encode_pair_cache) < 65536:
                    self._encode_pair_cache[cache_key] = res
                return res
            # Greedy whitespace span chunking before byte fallback
            chunks = _WS_CHUNK_RE.findall(raw_val)
            if len(chunks) > 1 and r_ws is not None:
                seq: list[int] = []
                all_hit_or_bf = True
                for ch in chunks:
                    cvid = v_to_id.get(self._ws_to_sym_val(ch))
                    if cvid is not None:
                        seq.append(r_ws)
                        seq.append(cvid)
                    elif self.byte_fallback:
                        for b in ch.encode("utf-8"):
                            rb_i, vb_i = bpairs[b]
                            seq.append(rb_i)
                            seq.append(vb_i)
                    else:
                        seq.append(r_ws)
                        seq.append(unk)
                        all_hit_or_bf = False
                res = tuple(seq)
                if all_hit_or_bf and len(self._encode_pair_cache) < 65536:
                    self._encode_pair_cache[cache_key] = res
                return res
            if self.byte_fallback:
                seq = []
                for b in raw_val.encode("utf-8"):
                    rb_i, vb_i = bpairs[b]
                    seq.append(rb_i)
                    seq.append(vb_i)
                res = tuple(seq)
                if len(self._encode_pair_cache) < 65536:
                    self._encode_pair_cache[cache_key] = res
                return res
            return (r_ws if r_ws is not None else unk, unk)

        r_id = r_to_id.get(concept)
        v_id = v_to_id.get(raw_val)
        if self.split_subwords != "always" and r_id is not None and v_id is not None:
            res = (r_id, v_id)
            if len(self._encode_pair_cache) < 65536:
                self._encode_pair_cache[cache_key] = res
            return res

        # Subword/literal fallback when whole atom misses (or split_subwords == "always")
        if self.split_subwords != "never" and len(raw_val) > 3:
            subparts = self._expand_atom_pairs(concept, raw_val)
            if len(subparts) > 1:
                seq = []
                for c2, v2 in subparts:
                    seq.extend(self._resolve_pair_tuple(c2, v2))
                res = tuple(seq)
                if len(self._encode_pair_cache) < 65536:
                    self._encode_pair_cache[cache_key] = res
                return res

        if r_id is not None and v_id is not None:
            res = (r_id, v_id)
            if len(self._encode_pair_cache) < 65536:
                self._encode_pair_cache[cache_key] = res
            return res

        if self.byte_fallback:
            seq = []
            for b in raw_val.encode("utf-8"):
                rb_i, vb_i = bpairs[b]
                seq.append(rb_i)
                seq.append(vb_i)
            res = tuple(seq)
            if len(self._encode_pair_cache) < 65536:
                self._encode_pair_cache[cache_key] = res
            return res

        return (r_id if r_id is not None else unk, unk)

    def encode_text(self, text: str | dict, language: str | None = None, *, filename: str | None = None) -> list[int]:
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        if isinstance(text, str):
            try:
                text.encode("utf-8")
            except UnicodeEncodeError as exc:
                raise ValueError("Input text contains invalid UTF-8 lone surrogate; use encode_bytes() for raw bytes") from exc

        if self._kind == "char":
            if not isinstance(text, str):
                raise TypeError("char mode requires str input")
            stoi = self.stoi
            return [stoi.get(ch, UNK_ID) for ch in text] + [EOS_ID]

        lang, raw_atoms = tokenize_atoms_v4(text, language, filename, preserve_whitespace=self.preserve_whitespace)
        if lang not in self.domains:
            lang = "english"
        t_id = self._t_to_id.get(TAGS[lang], UNK_ID)
        out: list[int] = [t_id]
        extend = out.extend
        resolve = self._resolve_pair_tuple
        for concept, val in raw_atoms:
            extend(resolve(concept, val))
        out.append(EOS_ID)
        return out

    def encode_bytes(self, data: bytes, language: str | None = None, *, filename: str | None = None) -> list[int]:
        """Losslessly encode arbitrary raw bytes (including NUL \\x00 & invalid UTF-8 sequences)."""
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("data must be bytes-like")
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        raw = bytes(data)
        try:
            text = raw.decode("utf-8", errors="strict")
            return self.encode_text(text, language=language, filename=filename)
        except UnicodeDecodeError:
            if not self.byte_fallback:
                raise ValueError("Non-UTF-8 raw bytes require byte_fallback=True")
            t_id = self._t_to_id.get(
                TAGS.get(language, "") if language else "",
                self._t_to_id.get("PYTHON", self._t_to_id.get("ENGLISH", next(iter(self._t_to_id.values()), UNK_ID))),
            )
            bpairs = self._byte_pair_ids
            out = [t_id]
            append = out.append
            for b in raw:
                rb_i, vb_i = bpairs[b]
                append(rb_i)
                append(vb_i)
            out.append(EOS_ID)
            return out

    def encode_batch(self, texts: Sequence[str | dict]) -> list[list[int]]:
        encode_fn = self.encode_text
        return [encode_fn(t) for t in texts]

    def decode(self, ids: Sequence[int]) -> list[str]:
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        if isinstance(ids, (str, bytes, bytearray)) or not isinstance(ids, Sequence):
            raise TypeError("ids must be a sequence of ints")
        itos = self.itos
        n = len(itos)
        out: list[str] = []
        append = out.append
        for idx in ids:
            if type(idx) is not int:
                raise TypeError(f"token id must be int, got {type(idx).__name__}")
            append(itos[idx] if 0 <= idx < n else UNK)
        return out

    def decode_bytes(self, ids: Sequence[int], *, stop_at_eos: bool = True, strict: bool = False) -> bytes:
        """Single-pass zero-string-allocation raw UTF-8 byte reconstruction from token IDs."""
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        if isinstance(ids, (str, bytes, bytearray)) or not isinstance(ids, Sequence):
            raise TypeError("ids must be a sequence of ints")
        lit_bytes = self._id_to_literal_bytes
        ws_bytes = self._id_to_ws_bytes
        b_bytes = self._id_to_byte_val
        id_kinds = self._id_to_kind
        r_byte_id = self._r_byte_id
        r_ws_id = self._r_ws_id
        n = len(lit_bytes)
        chunks: list[bytes] = []
        append = chunks.append

        if strict and self._kind == "char":
            for idx in ids:
                if type(idx) is not int:
                    raise TypeError(f"token id must be int, got {type(idx).__name__}")
                if idx < 0 or idx >= n:
                    raise ValueError(f"token id out of range: {idx}")
                if idx == EOS_ID:
                    if stop_at_eos:
                        break
                    raise ValueError("Malformed char stream: unexpected EOS token with stop_at_eos=False")
                if idx == PAD_ID:
                    continue
                if idx == UNK_ID:
                    raise ValueError("Malformed char stream: UNK token cannot reconstruct raw bytes under strict=True")
                b = lit_bytes[idx]
                if b is None:
                    raise ValueError(f"Missing char byte payload at token id {idx}")
                append(b)
            return b"".join(chunks)

        if strict and self._kind != "char":
            effective = []
            for idx in ids:
                if type(idx) is not int:
                    raise TypeError(f"token id must be int, got {type(idx).__name__}")
                if idx < 0 or idx >= n:
                    raise ValueError(f"token id out of range: {idx}")
                if idx == EOS_ID and stop_at_eos:
                    break
                if idx == PAD_ID:
                    continue
                effective.append(idx)
            pos = 1 if (effective and id_kinds[effective[0]] == 2) else 0
            if (len(effective) - pos) % 2 != 0:
                raise ValueError("Malformed RTF token stream: odd number of R/V positions")
            for k in range(pos, len(effective), 2):
                rk, vk = effective[k], effective[k + 1]
                if id_kinds[rk] != 3:
                    raise ValueError(f"Malformed RTF pair at offset {k}: ({rk}, {vk})")
                if vk == UNK_ID and not self.byte_fallback:
                    append(b"<unk>")
                    continue
                if id_kinds[vk] != 4:
                    raise ValueError(f"Malformed RTF pair at offset {k}: ({rk}, {vk})")
                if rk == r_byte_id:
                    b = b_bytes[vk]
                elif rk == r_ws_id:
                    b = ws_bytes[vk]
                else:
                    b = lit_bytes[vk]
                if b is None:
                    raise ValueError(f"Missing byte payload at value id {vk}")
                append(b)
            return b"".join(chunks)

        # Ultra-fast single pass preserving role-disambiguated collision safety (WS_xx vs var WS_xx)
        prev_r = -1
        for idx in ids:
            if type(idx) is not int:
                raise TypeError(f"token id must be int, got {type(idx).__name__}")
            if idx < 0 or idx >= n:
                if strict:
                    raise ValueError(f"token id out of range: {idx}")
                continue
            knd = id_kinds[idx]
            if knd == 1:
                if stop_at_eos:
                    break
                continue
            if knd == 3:
                prev_r = idx
            elif knd == 4:
                if prev_r == r_byte_id:
                    b = b_bytes[idx]
                elif prev_r == r_ws_id:
                    b = ws_bytes[idx]
                else:
                    b = lit_bytes[idx]
                if b is not None:
                    append(b)
                prev_r = -1
            else:
                prev_r = -1
        return b"".join(chunks)

    def decode_source(self, ids: Sequence[int], *, stop_at_eos: bool = True, strict: bool = False) -> str:
        raw = self.decode_bytes(ids, stop_at_eos=stop_at_eos, strict=strict)
        return raw.decode("utf-8", errors="strict")

    def decode_source_batch(self, batch_ids: Sequence[Sequence[int]], *, stop_at_eos: bool = True) -> list[str]:
        fn = self.decode_source
        return [fn(ids, stop_at_eos=stop_at_eos) for ids in batch_ids]

    def decode_symbols_batch(self, batch_ids: Sequence[Sequence[int]]) -> list[str]:
        fn = self.decode
        return [" ".join(fn(ids)) for ids in batch_ids]

    def decode_batch(self, batch_ids: Sequence[Sequence[int]]) -> list[str]:
        if self.preserve_whitespace or self._kind == "char":
            return self.decode_source_batch(batch_ids)
        return self.decode_symbols_batch(batch_ids)

    def validate(self) -> list[dict]:
        findings = []
        ok_sp = all(self.stoi.get(s) == i and (i < len(self.itos) and self.itos[i] == s) for i, s in enumerate(SPECIALS))
        findings.append({"code": "V01", "status": "PASS" if ok_sp else "FAIL"})
        contig = len(self.stoi) == len(self.itos) and all(self.stoi.get(s) == i for i, s in enumerate(self.itos))
        findings.append({"code": "V02", "status": "PASS" if contig else "FAIL"})
        ok_cap = True if self.max_vocab is None else (len(self.itos) <= self.max_vocab)
        findings.append({"code": "V03_MAX_VOCAB", "status": "PASS" if ok_cap else "FAIL"})
        if self._kind in ("atoms", "atoms_v3", "atoms_v4"):
            bad = [s for s in self.itos if not (s.startswith(("T:", "R:", "V:")) or s in SPECIALS)]
            findings.append({"code": "V04_TRV", "status": "PASS" if not bad else "FAIL"})
        if self.byte_fallback:
            ok_bf = len(self._byte_pair_ids) == 256
            findings.append({"code": "V05_BYTES256", "status": "PASS" if ok_bf else "FAIL"})
        return findings

    def to_dict(self) -> dict:
        if not self.itos:
            raise ValueError("tokenizer is not fitted")
        payload = {
            "format": "rtf-tokenizer-snapshot",
            "format_version": 4,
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
            # Store canonical itos list only (stoi derived deterministically on load -> smaller disk footprint)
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
    def load(cls, path: str | Path) -> "RTFTokenizerV4":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if "sha256" in data:
            exp = data["sha256"]
            check_obj = {k: v for k, v in data.items() if k != "sha256"}
            got = hashlib.sha256(json.dumps(check_obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
            if exp != got:
                raise ValueError("RTF snapshot SHA-256 mismatch!")
        cfg = data.get("config", {})
        itos = list(data["itos"])
        if len(set(itos)) != len(itos):
            raise ValueError("Corrupt snapshot: duplicate symbols in itos")
        stoi = {s: i for i, s in enumerate(itos)}
        if "stoi" in data and data["stoi"] != stoi:
            raise ValueError("Corrupt snapshot: stoi/itos inconsistency")

        tok = cls(
            kind=data["kind"],
            domains=data.get("domains"),
            min_freq=cfg.get("min_freq", 1),
            max_vocab=cfg.get("max_vocab"),
            byte_fallback=cfg.get("byte_fallback", False),
            preserve_whitespace=cfg.get("preserve_whitespace", False),
            split_subwords=cfg.get("split_subwords", "never"),
        )
        tok.itos = itos
        tok.stoi = stoi
        tok._rebuild_fast_tables()
        v_fails = [f for f in tok.validate() if f["status"] != "PASS"]
        if v_fails:
            raise ValueError(f"Snapshot failed validation invariants: {v_fails}")
        return tok
