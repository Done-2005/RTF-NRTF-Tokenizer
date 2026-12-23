//! Independent Rust implementation of RTF v0.4.1 (`relational-token-framework-v4`).
//! Preserves strict `[T:<DOMAIN>, R:<ROLE>, V:<VALUE>]` semantics, byte-exact round-trip,
//! `0.4.1` defect fixes (`DEF-NEW-RTF-01..04`), and Python v4 JSON snapshot compatibility.
//! Zero dependency on NRTF.

use regex::Regex;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::fmt;
use std::fs;
use std::path::Path;
use std::sync::OnceLock;

pub const VERSION: &str = "0.4.1";
pub const PAD: &str = "<pad>";
pub const UNK: &str = "<unk>";
pub const EOS: &str = "<eos>";
pub const SPECIALS: [&str; 3] = [PAD, UNK, EOS];
pub const PAD_ID: usize = 0;
pub const UNK_ID: usize = 1;
pub const EOS_ID: usize = 2;

const SEEDED_WS_SPANS: [&str; 17] = [
    " ", "\n", "  ", "    ", "        ", "            ", "                ", "\t", "\r\n", "\n\n",
    "\n    ", "\n        ", "\n            ", "\n                ", "\r", "\x0c", "\x0b",
];

#[derive(Debug, Clone)]
pub struct RtfError(pub String);

impl fmt::Display for RtfError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for RtfError {}

fn err<T>(msg: impl Into<String>) -> Result<T, RtfError> {
    Err(RtfError(msg.into()))
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum RtfKind {
    #[serde(rename = "atoms_v4")]
    AtomsV4,
    #[serde(rename = "atoms_v3")]
    AtomsV3,
    #[serde(rename = "atoms")]
    Atoms,
    #[serde(rename = "char")]
    Char,
}

impl RtfKind {
    pub fn is_atom(self) -> bool {
        matches!(self, RtfKind::AtomsV4 | RtfKind::AtomsV3)
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum SubwordPolicy {
    #[serde(rename = "fallback")]
    Fallback,
    #[serde(rename = "always")]
    Always,
    #[serde(rename = "never")]
    Never,
}

#[derive(Debug, Clone)]
pub struct RtfConfig {
    pub kind: RtfKind,
    pub domains: Vec<String>,
    pub min_freq: usize,
    pub max_vocab: Option<usize>,
    pub byte_fallback: bool,
    pub preserve_whitespace: bool,
    pub split_subwords: SubwordPolicy,
}

impl Default for RtfConfig {
    fn default() -> Self {
        Self {
            kind: RtfKind::AtomsV4,
            domains: vec![
                "python".into(),
                "java".into(),
                "math".into(),
                "tool".into(),
                "english".into(),
            ],
            min_freq: 2,
            max_vocab: None,
            byte_fallback: true,
            preserve_whitespace: true,
            split_subwords: SubwordPolicy::Fallback,
        }
    }
}

#[derive(Debug, Clone, Default)]
pub struct EncodeStats {
    pub total_tokens: usize,
    pub t_tokens: usize,
    pub r_tokens: usize,
    pub v_tokens: usize,
    pub eos_tokens: usize,
    pub ws_atoms: usize,
    pub ws_pair_tokens: usize,
    pub fallback_value_tokens: usize,
    pub fallback_pair_tokens: usize,
    pub role_counts: HashMap<String, usize>,
    pub fallback_by_role: HashMap<String, usize>,
    pub fallback_by_val: HashMap<String, usize>,
}

pub fn domain_tag(lang: &str) -> &'static str {
    match lang {
        "python" => "PYTHON",
        "java" => "JAVA",
        "math" => "MATH",
        "tool" => "TOOL_CALL",
        _ => "ENGLISH",
    }
}

fn ext_to_domain(ext: &str) -> Option<&'static str> {
    match ext {
        ".py" | ".pyw" | ".pyi" => Some("python"),
        ".java" => Some("java"),
        ".tex" | ".math" => Some("math"),
        ".tool" | ".tcall" | ".functions" => Some("tool"),
        ".txt" | ".md" | ".csv" | ".json" | ".log" => Some("english"),
        _ => None,
    }
}

fn word_fallback(lang: &str) -> &'static str {
    match lang {
        "english" => "WORD",
        _ => "VARIABLE_BINDING",
    }
}

fn keyword_role(lang: &str, tok: &str) -> Option<&'static str> {
    match lang {
        "python" => match tok {
            "if" | "elif" => Some("CONDITIONAL_LOGIC"),
            "else" => Some("ELSE_BRANCH"),
            "def" | "async" | "lambda" => Some("FUNCTION_DECLARATION"),
            "for" | "while" => Some("LOOP_CONSTRUCT"),
            "in" => Some("RANGE_EXPRESSION"),
            "class" => Some("CLASS_DECLARATION"),
            "import" | "from" | "as" => Some("MODULE_IMPORT"),
            "return" | "yield" => Some("RETURN_STATEMENT"),
            "and" | "or" | "not" => Some("BOOLEAN_OPERATOR"),
            "True" | "False" | "None" => Some("BOOLEAN_LITERAL"),
            "print" => Some("FUNCTION_CALL"),
            "try" | "except" | "raise" => Some("EXCEPTION_HANDLING"),
            "with" => Some("CONTEXT_MANAGER"),
            _ => None,
        },
        "java" => match tok {
            "if" | "switch" | "case" => Some("CONDITIONAL_LOGIC"),
            "else" => Some("ELSE_BRANCH"),
            "for" | "while" | "do" => Some("LOOP_CONSTRUCT"),
            "class" | "interface" | "enum" | "record" => Some("CLASS_DECLARATION"),
            "new" | "println" | "printf" => Some("FUNCTION_CALL"),
            "return" => Some("RETURN_STATEMENT"),
            "import" => Some("MODULE_IMPORT"),
            "=" => Some("ASSIGNMENT_STATEMENT"),
            "<" | ">" | "<=" | ">=" | "==" | "!=" => Some("RELATIONAL_OPERATOR"),
            "+" | "-" | "*" | "/" | "%" => Some("ARITHMETIC_OPERATOR"),
            "&&" | "||" | "!" => Some("BOOLEAN_OPERATOR"),
            "true" | "false" => Some("BOOLEAN_LITERAL"),
            _ => None,
        },
        "math" => match tok {
            "=" | "<" | ">" | "<=" | ">=" | "!=" | "==" => Some("RELATIONAL_OPERATOR"),
            "+" | "-" | "*" | "/" | "^" | "%" => Some("ARITHMETIC_OPERATOR"),
            _ => None,
        },
        "tool" => match tok {
            "function" | "name" => Some("FUNCTION_NAME"),
            "arguments" => Some("ARGUMENTS"),
            "argument" => Some("ARGUMENT_NAME"),
            _ => None,
        },
        "english" => match tok {
            "the" | "a" | "an" | "this" | "that" | "these" | "those" => Some("DETERMINER"),
            "is" | "are" | "was" | "were" | "be" => Some("VERB_BE"),
            "to" => Some("INFINITIVE_PARTICLE"),
            "of" | "in" | "on" | "at" | "for" | "with" | "by" | "from" => Some("PREPOSITION"),
            "and" | "or" | "but" => Some("CONJUNCTION"),
            "not" | "no" => Some("NEGATION"),
            "it" | "he" | "she" | "we" | "they" | "you" | "i" => Some("PRONOUN"),
            _ => None,
        },
        _ => None,
    }
}

fn fast_classify(lang: &str, tok: &str) -> &'static str {
    if let Some(c) = keyword_role(lang, tok) {
        return c;
    }
    let bytes = tok.as_bytes();
    let ch0 = bytes[0];
    if bytes.len() > 1 && (ch0 == b'"' || ch0 == b'\'') && bytes[bytes.len() - 1] == ch0 {
        return "STRING_LITERAL";
    }
    if ch0.is_ascii_digit() {
        if bytes.len() > 2 && matches!(bytes[1], b'x' | b'X' | b'b' | b'B' | b'o' | b'O') {
            return "INTEGER_LITERAL";
        }
        if bytes.iter().any(|&b| b == b'.' || b == b'e' || b == b'E') {
            return "FLOAT_LITERAL";
        }
        return "INTEGER_LITERAL";
    }
    if ch0.is_ascii_alphabetic() || ch0 == b'_' {
        return word_fallback(lang);
    }
    keyword_role("math", tok).unwrap_or("DELIMITER")
}

fn token_re_v4() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(concat!(
            r#""(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'"#,
            r"|0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+",
            r"|\d+(?:_\d+)*(?:\.\d+(?:_\d+)*)?(?:[eE][+-]?\d+)?",
            r"|[A-Za-z_][A-Za-z0-9_]*(?:'[A-Za-z0-9_]+)*",
            r"|\*\*=|//=|>>=|<<=|:=|==|!=|<=|>=|&&|\|\||\*\*|//|<<|>>|\+=|-=|\*=|/=|%=|&=|\|=|\^=|@=|->|::|<-|[^\s]",
        ))
        .expect("valid _TOKEN_RE_V4")
    })
}

fn literal_piece_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"[A-Za-z_][A-Za-z0-9_]*|\d+| +|\s+|[^\sA-Za-z0-9_]")
            .expect("valid _LITERAL_PIECE_RE")
    })
}

fn ws_chunk_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(concat!(
            r"(?s)\n                |\n            |\n        |\n    |",
            r"                |            |        |    |  |",
            r"\n\n|\r\n|\n|\t| |.",
        ))
        .expect("valid _WS_CHUNK_RE")
    })
}

fn py_head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"(?m)\bdef\s+\w+\s*\(|^\s*(?:import|from)\s+\w+|\bclass\s+\w+|\bself\.\w+")
            .expect("valid _PY_HEAD_RE")
    })
}

fn java_head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"\bpublic\s+(?:class|static)\b|System\.out\.print").expect("valid _JAVA_HEAD_RE")
    })
}

fn tool_head_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r#""?(?:function|arguments)"?\s*:"#).expect("valid _TOOL_HEAD_RE"))
}

fn is_word_byte(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b'_'
}

fn has_math_head(head: &str) -> bool {
    // Matches `(?<![A-Za-z0-9_])\\?(?:gt|leq|times|sum|int)_?(?![A-Za-z0-9_])|=\s*[0-9()+\-*/^]`
    static EQ_RE: OnceLock<Regex> = OnceLock::new();
    let eq_re = EQ_RE.get_or_init(|| Regex::new(r"=\s*[0-9()+\-*/^]").expect("valid eq regex"));
    if eq_re.is_match(head) {
        return true;
    }
    let bytes = head.as_bytes();
    let words: [&[u8]; 5] = [b"gt", b"leq", b"times", b"sum", b"int"];
    let mut i = 0;
    while i < bytes.len() {
        let prev_ok = i == 0 || !is_word_byte(bytes[i - 1]);
        if prev_ok {
            let mut j = i;
            if bytes[j] == b'\\' {
                j += 1;
            }
            for w in words {
                if bytes[j..].starts_with(w) {
                    let mut k = j + w.len();
                    if k < bytes.len() && bytes[k] == b'_' {
                        k += 1;
                    }
                    if k == bytes.len() || !is_word_byte(bytes[k]) {
                        return true;
                    }
                }
            }
        }
        i += 1;
    }
    false
}

/// Exact hand-coded equivalent of Python `_SUBWORD_RE`:
/// `r"[A-Z]+(?=[A-Z][a-z]|_|\d|\b)|[A-Z]?[a-z0-9]+|_+|[0-9]+"`
pub fn split_subwords_exact(value: &str) -> Vec<&str> {
    let b = value.as_bytes();
    let n = b.len();
    let mut out = Vec::new();
    let mut i = 0;
    while i < n {
        if b[i].is_ascii_uppercase() {
            let mut j = i;
            while j < n && b[j].is_ascii_uppercase() {
                j += 1;
            }
            // Check lookahead: (?=[A-Z][a-z]|_|\d|\b)
            // Find the longest prefix k in (i+1..=j) satisfying the lookahead.
            let mut matched = None;
            let mut k = j;
            while k > i {
                let ok = if k == n {
                    true // \b at end after [A-Z]
                } else {
                    let next = b[k];
                    next == b'_'
                        || next.is_ascii_digit()
                        || !is_word_byte(next)
                        || (next.is_ascii_uppercase() && k + 1 < n && b[k + 1].is_ascii_lowercase())
                };
                if ok {
                    matched = Some(k);
                    break;
                }
                k -= 1;
            }
            if let Some(end) = matched {
                out.push(&value[i..end]);
                i = end;
                continue;
            }
            // Fall through to [A-Z]?[a-z0-9]+
            if i + 1 < n && (b[i + 1].is_ascii_lowercase() || b[i + 1].is_ascii_digit()) {
                let mut e = i + 2;
                while e < n && (b[e].is_ascii_lowercase() || b[e].is_ascii_digit()) {
                    e += 1;
                }
                out.push(&value[i..e]);
                i = e;
                continue;
            }
            i += 1;
        } else if b[i].is_ascii_lowercase() || b[i].is_ascii_digit() {
            let mut e = i + 1;
            while e < n && (b[e].is_ascii_lowercase() || b[e].is_ascii_digit()) {
                e += 1;
            }
            out.push(&value[i..e]);
            i = e;
        } else if b[i] == b'_' {
            let mut e = i + 1;
            while e < n && b[e] == b'_' {
                e += 1;
            }
            out.push(&value[i..e]);
            i = e;
        } else {
            // Advance past non-matching UTF-8 char
            let ch_len = value[i..].chars().next().map(|c| c.len_utf8()).unwrap_or(1);
            i += ch_len;
        }
    }
    out
}

pub fn detect_domain_v4(text: &str, filename: Option<&str>) -> &'static str {
    if let Some(fname) = filename {
        if let Some(pos) = fname.rfind('.') {
            let ext = fname[pos..].to_ascii_lowercase();
            if let Some(d) = ext_to_domain(&ext) {
                return d;
            }
        }
    }
    // Slice at UTF-8 char boundary around 4000 chars
    let head = match text.char_indices().nth(4000) {
        Some((idx, _)) => &text[..idx],
        None => text,
    };
    let mut s_py = 0i32;
    let mut s_java = 0i32;
    let mut s_math = 0i32;
    let mut s_tool = 0i32;
    if tool_head_re().is_match(head) {
        s_tool = 2;
    }
    if py_head_re().is_match(head) {
        s_py += 3;
    }
    if java_head_re().is_match(head) {
        s_java += 4;
    }
    if has_math_head(head) {
        s_math += 2;
    }
    let candidates = [("python", s_py), ("java", s_java), ("math", s_math), ("tool", s_tool)];
    let mut best = ("python", s_py);
    for c in &candidates[1..] {
        if c.1 > best.1 {
            best = *c;
        }
    }
    if best.1 > 0 { best.0 } else { "english" }
}

pub fn tokenize_atoms_v4<'a>(
    text: &'a str,
    language: Option<&'a str>,
    filename: Option<&str>,
    preserve_whitespace: bool,
) -> (&'static str, Vec<(&'static str, &'a str)>) {
    let raw_lang = language.unwrap_or_else(|| detect_domain_v4(text, filename));
    let lang = match raw_lang {
        "python" => "python",
        "java" => "java",
        "math" => "math",
        "tool" => "tool",
        _ => "english",
    };
    let re = token_re_v4();
    let mut out = Vec::with_capacity(text.len() / 3 + 4);
    if preserve_whitespace {
        let mut pos = 0;
        for m in re.find_iter(text) {
            let s = m.start();
            let e = m.end();
            if s > pos {
                out.push(("WHITESPACE", &text[pos..s]));
            }
            let tok = m.as_str();
            out.push((fast_classify(lang, tok), tok));
            pos = e;
        }
        if pos < text.len() {
            out.push(("WHITESPACE", &text[pos..]));
        }
    } else {
        for m in re.find_iter(text) {
            let tok = m.as_str();
            if !tok.chars().all(char::is_whitespace) {
                out.push((fast_classify(lang, tok), tok));
            }
        }
    }
    (lang, out)
}

fn hex_encode(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut s = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        s.push(HEX[(b >> 4) as usize] as char);
        s.push(HEX[(b & 0xf) as usize] as char);
    }
    s
}

fn hex_decode(s: &str) -> Option<Vec<u8>> {
    if s.len() % 2 != 0 {
        return None;
    }
    let bytes = s.as_bytes();
    let mut out = Vec::with_capacity(bytes.len() / 2);
    for pair in bytes.chunks_exact(2) {
        let hi = (pair[0] as char).to_digit(16)?;
        let lo = (pair[1] as char).to_digit(16)?;
        out.push(((hi << 4) | lo) as u8);
    }
    Some(out)
}

#[inline]
fn ws_to_sym_val(raw_ws: &str) -> String {
    let mut s = String::with_capacity(3 + raw_ws.len() * 2);
    s.push_str("WS_");
    s.push_str(&hex_encode(raw_ws.as_bytes()));
    s
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct SnapshotConfig {
    min_freq: usize,
    max_vocab: Option<usize>,
    byte_fallback: bool,
    preserve_whitespace: bool,
    split_subwords: SubwordPolicy,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct SnapshotPayload {
    format: String,
    format_version: u32,
    package_version: String,
    kind: RtfKind,
    domains: Vec<String>,
    config: SnapshotConfig,
    itos: Vec<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    sha256: Option<String>,
}

pub struct RTFTokenizerV4 {
    pub config: RtfConfig,
    pub stoi: HashMap<String, usize>,
    pub itos: Vec<String>,
    t_to_id: HashMap<String, usize>,
    r_to_id: HashMap<String, usize>,
    v_to_id: HashMap<String, usize>,
    r_byte_id: isize,
    r_ws_id: isize,
    byte_pair_ids: Vec<(usize, usize)>,
    id_to_literal_bytes: Vec<Option<Vec<u8>>>,
    id_to_ws_bytes: Vec<Option<Vec<u8>>>,
    id_to_byte_val: Vec<Option<u8>>,
    id_to_kind: Vec<u8>, // 0=special, 1=EOS, 2=T, 3=R, 4=V
    encode_pair_cache: HashMap<(String, String), Vec<usize>>,
}

impl RTFTokenizerV4 {
    pub fn new(mut config: RtfConfig) -> Result<Self, RtfError> {
        config.min_freq = config.min_freq.max(1);
        if config.kind == RtfKind::Char {
            if let Some(mv) = config.max_vocab {
                if mv < SPECIALS.len() {
                    return err(format!("max_vocab={mv} must be >= {} for kind='char'", SPECIALS.len()));
                }
            }
            config.byte_fallback = false;
            config.preserve_whitespace = false;
            config.split_subwords = SubwordPolicy::Never;
        } else if !config.kind.is_atom() {
            config.byte_fallback = false;
            config.preserve_whitespace = false;
            config.split_subwords = SubwordPolicy::Never;
        }
        Ok(Self {
            config,
            stoi: HashMap::new(),
            itos: Vec::new(),
            t_to_id: HashMap::new(),
            r_to_id: HashMap::new(),
            v_to_id: HashMap::new(),
            r_byte_id: -2,
            r_ws_id: -2,
            byte_pair_ids: Vec::new(),
            id_to_literal_bytes: Vec::new(),
            id_to_ws_bytes: Vec::new(),
            id_to_byte_val: Vec::new(),
            id_to_kind: Vec::new(),
            encode_pair_cache: HashMap::new(),
        })
    }

    pub fn vocab_size(&self) -> usize {
        self.itos.len()
    }

    fn rebuild_fast_tables(&mut self) -> Result<(), RtfError> {
        self.t_to_id.clear();
        self.r_to_id.clear();
        self.v_to_id.clear();
        let n = self.itos.len();
        self.id_to_literal_bytes = Vec::with_capacity(n);
        self.id_to_ws_bytes = Vec::with_capacity(n);
        self.id_to_byte_val = Vec::with_capacity(n);
        self.id_to_kind = Vec::with_capacity(n);

        for (idx, sym) in self.itos.iter().enumerate() {
            if sym == EOS {
                self.id_to_literal_bytes.push(None);
                self.id_to_ws_bytes.push(None);
                self.id_to_byte_val.push(None);
                self.id_to_kind.push(1);
            } else if sym == PAD || sym == UNK {
                self.id_to_literal_bytes.push(None);
                self.id_to_ws_bytes.push(None);
                self.id_to_byte_val.push(None);
                self.id_to_kind.push(0);
            } else if let Some(rest) = sym.strip_prefix("T:") {
                self.t_to_id.insert(rest.to_string(), idx);
                self.id_to_literal_bytes.push(None);
                self.id_to_ws_bytes.push(None);
                self.id_to_byte_val.push(None);
                self.id_to_kind.push(2);
            } else if let Some(rest) = sym.strip_prefix("R:") {
                self.r_to_id.insert(rest.to_string(), idx);
                self.id_to_literal_bytes.push(None);
                self.id_to_ws_bytes.push(None);
                self.id_to_byte_val.push(None);
                self.id_to_kind.push(3);
            } else if let Some(val) = sym.strip_prefix("V:") {
                self.v_to_id.insert(val.to_string(), idx);
                self.id_to_literal_bytes.push(Some(val.as_bytes().to_vec()));
                let b_val = if val.len() == 4 && val.starts_with("B_") {
                    u8::from_str_radix(&val[2..], 16).ok()
                } else {
                    None
                };
                let ws_val = if let Some(hex_s) = val.strip_prefix("WS_") {
                    hex_decode(hex_s)
                } else {
                    None
                };
                self.id_to_byte_val.push(b_val);
                self.id_to_ws_bytes.push(ws_val);
                self.id_to_kind.push(4);
            } else {
                self.id_to_literal_bytes.push(Some(sym.as_bytes().to_vec()));
                self.id_to_ws_bytes.push(None);
                self.id_to_byte_val.push(None);
                self.id_to_kind.push(4);
            }
        }

        self.r_byte_id = self.r_to_id.get("UTF8_BYTE").map(|&i| i as isize).unwrap_or(-2);
        self.r_ws_id = self.r_to_id.get("WHITESPACE").map(|&i| i as isize).unwrap_or(-2);

        self.byte_pair_ids.clear();
        if self.config.byte_fallback && self.r_byte_id >= 0 {
            let rb = self.r_byte_id as usize;
            self.byte_pair_ids.reserve(256);
            for b in 0..=255u8 {
                let key = format!("B_{b:02x}");
                match self.v_to_id.get(&key) {
                    Some(&vid) => self.byte_pair_ids.push((rb, vid)),
                    None => return err(format!("Missing byte fallback token V:{key}")),
                }
            }
        }
        self.encode_pair_cache.clear();
        Ok(())
    }

    fn expand_atom_pairs<'a>(&self, concept: &'a str, value: &'a str) -> Vec<(&'static str, &'a str)> {
        let static_c = match concept {
            "VARIABLE_BINDING" => "VARIABLE_BINDING",
            "WORD" => "WORD",
            "SUBWORD_CONT" => "SUBWORD_CONT",
            "STRING_LITERAL" => "STRING_LITERAL",
            _ => return vec![],
        };
        if self.config.split_subwords == SubwordPolicy::Never {
            return vec![];
        }
        if matches!(static_c, "VARIABLE_BINDING" | "WORD" | "SUBWORD_CONT") && value.len() > 4 {
            let parts = split_subwords_exact(value);
            if parts.len() > 1 && parts.iter().map(|s| s.len()).sum::<usize>() == value.len() {
                return parts
                    .into_iter()
                    .enumerate()
                    .map(|(i, p)| (if i == 0 { static_c } else { "SUBWORD_CONT" }, p))
                    .collect();
            }
        }
        if static_c == "STRING_LITERAL" && value.len() > 4 {
            let parts: Vec<&str> = literal_piece_re().find_iter(value).map(|m| m.as_str()).collect();
            if parts.len() > 1 && parts.iter().map(|s| s.len()).sum::<usize>() == value.len() {
                let last = parts.len() - 1;
                return parts
                    .into_iter()
                    .enumerate()
                    .map(|(i, p)| {
                        let role = if p.chars().all(char::is_whitespace) {
                            "WHITESPACE"
                        } else if i == 0 || i == last {
                            "STRING_LITERAL"
                        } else {
                            "SUBWORD_CONT"
                        };
                        (role, p)
                    })
                    .collect();
            }
        }
        vec![]
    }

    pub fn fit_texts(&mut self, texts: &[String]) -> Result<(), RtfError> {
        if self.config.kind == RtfKind::Char {
            let mut chars: Vec<char> = texts
                .iter()
                .flat_map(|t| t.chars())
                .collect::<HashSet<_>>()
                .into_iter()
                .collect();
            chars.sort_unstable();
            let mut ordered: Vec<String> = SPECIALS.iter().map(|s| (*s).to_string()).collect();
            for ch in chars {
                ordered.push(ch.to_string());
            }
            if let Some(mv) = self.config.max_vocab {
                ordered.truncate(mv.max(SPECIALS.len()));
            }
            self.stoi = ordered.iter().enumerate().map(|(i, s)| (s.clone(), i)).collect();
            self.itos = ordered;
            return self.rebuild_fast_tables();
        }

        let mut counts: HashMap<String, usize> = HashMap::new();
        let mut always_keep: HashSet<String> = HashSet::new();
        // DEF-NEW-RTF-04 fix: seed ONLY tags belonging to configured self.domains
        for d in &self.config.domains {
            always_keep.insert(format!("T:{}", domain_tag(d)));
        }
        if self.config.byte_fallback {
            always_keep.insert("R:UTF8_BYTE".into());
            for b in 0..=255u8 {
                always_keep.insert(format!("V:B_{b:02x}"));
            }
        }
        if self.config.preserve_whitespace {
            always_keep.insert("R:WHITESPACE".into());
            for ws in SEEDED_WS_SPANS {
                always_keep.insert(format!("V:{}", ws_to_sym_val(ws)));
            }
        }
        always_keep.insert("R:SUBWORD_CONT".into());
        always_keep.insert("R:DELIMITER".into());

        let ws_re = ws_chunk_re();
        for item in texts {
            let (lang_raw, raw_atoms) =
                tokenize_atoms_v4(item, None, None, self.config.preserve_whitespace);
            let lang = if self.config.domains.iter().any(|d| d == lang_raw) {
                lang_raw
            } else {
                self.config.domains.first().map(|s| s.as_str()).unwrap_or("english")
            };
            *counts.entry(format!("T:{}", domain_tag(lang))).or_insert(0) += 1;

            for (concept, val) in raw_atoms {
                if concept == "WHITESPACE" {
                    let ws_val = ws_to_sym_val(val);
                    *counts.entry("R:WHITESPACE".into()).or_insert(0) += 1;
                    *counts.entry(format!("V:{ws_val}")).or_insert(0) += 1;
                    let chunks: Vec<&str> = ws_re.find_iter(val).map(|m| m.as_str()).collect();
                    if chunks.len() > 1 {
                        for ch in chunks {
                            *counts.entry(format!("V:{}", ws_to_sym_val(ch))).or_insert(0) += 1;
                        }
                    }
                    continue;
                }
                *counts.entry(format!("R:{concept}")).or_insert(0) += 1;
                *counts.entry(format!("V:{val}")).or_insert(0) += 1;
                if self.config.split_subwords != SubwordPolicy::Never {
                    let exp = self.expand_atom_pairs(concept, val);
                    if exp.len() > 1 {
                        for (c2, v2) in exp {
                            let v2_s = if c2 == "WHITESPACE" {
                                ws_to_sym_val(v2)
                            } else {
                                v2.to_string()
                            };
                            *counts.entry(format!("R:{c2}")).or_insert(0) += 1;
                            *counts.entry(format!("V:{v2_s}")).or_insert(0) += 1;
                        }
                    }
                }
            }
        }

        let specials_set: HashSet<&str> = SPECIALS.iter().copied().collect();
        let kept_non_special: HashSet<String> = always_keep
            .into_iter()
            .filter(|s| !specials_set.contains(s.as_str()))
            .collect();
        let core_min = SPECIALS.len() + kept_non_special.len();
        if let Some(mv) = self.config.max_vocab {
            if mv < core_min {
                return err(format!(
                    "max_vocab={mv} cannot be smaller than structural+byte core ({core_min})"
                ));
            }
        }

        let mut cands: Vec<(String, usize)> = counts
            .into_iter()
            .filter(|(sym, cnt)| {
                !kept_non_special.contains(sym)
                    && !specials_set.contains(sym.as_str())
                    && (self.config.kind == RtfKind::Atoms
                        || *cnt >= self.config.min_freq
                        || sym.starts_with("R:"))
            })
            .collect();
        cands.sort_by(|a, b| {
            let ra = a.0.starts_with("R:") as u8;
            let rb = b.0.starts_with("R:") as u8;
            rb.cmp(&ra).then_with(|| b.1.cmp(&a.1)).then_with(|| a.0.cmp(&b.0))
        });
        if let Some(mv) = self.config.max_vocab {
            cands.truncate(mv.saturating_sub(core_min));
        }

        let mut kept_sorted: Vec<String> = kept_non_special.into_iter().collect();
        kept_sorted.sort();
        let mut ordered: Vec<String> = SPECIALS.iter().map(|s| (*s).to_string()).collect();
        ordered.extend(kept_sorted);
        ordered.extend(cands.into_iter().map(|(s, _)| s));

        self.stoi = ordered.iter().enumerate().map(|(i, s)| (s.clone(), i)).collect();
        self.itos = ordered;
        self.rebuild_fast_tables()
    }

    fn resolve_pair_into(&mut self, concept: &str, raw_val: &str, out: &mut Vec<usize>, mut stats: Option<&mut EncodeStats>) {
        let key = (concept.to_string(), raw_val.to_string());
        if stats.is_none() {
            if let Some(cached) = self.encode_pair_cache.get(&key) {
                out.extend_from_slice(cached);
                return;
            }
        }
        let mut local = Vec::with_capacity(8);
        let mut all_cacheable = true;

        if concept == "WHITESPACE" {
            let r_ws = self.r_to_id.get("WHITESPACE").copied();
            let ws_sym = ws_to_sym_val(raw_val);
            let vid = self.v_to_id.get(&ws_sym).copied();
            if let (Some(ri), Some(vi)) = (r_ws, vid) {
                local.push(ri);
                local.push(vi);
                if let Some(st) = stats.as_deref_mut() {
                    st.ws_atoms += 1;
                    st.ws_pair_tokens += 2;
                    *st.role_counts.entry("WHITESPACE".into()).or_insert(0) += 1;
                }
            } else {
                let chunks: Vec<&str> = ws_chunk_re().find_iter(raw_val).map(|m| m.as_str()).collect();
                if chunks.len() > 1 && r_ws.is_some() {
                    let ri = r_ws.unwrap();
                    for ch in chunks {
                        if let Some(&cv) = self.v_to_id.get(&ws_to_sym_val(ch)) {
                            local.push(ri);
                            local.push(cv);
                            if let Some(st) = stats.as_deref_mut() {
                                st.ws_atoms += 1;
                                st.ws_pair_tokens += 2;
                                *st.role_counts.entry("WHITESPACE".into()).or_insert(0) += 1;
                            }
                        } else if self.config.byte_fallback {
                            for &b in ch.as_bytes() {
                                let (rb, vb) = self.byte_pair_ids[b as usize];
                                local.push(rb);
                                local.push(vb);
                            }
                            if let Some(st) = stats.as_deref_mut() {
                                let nb = ch.as_bytes().len();
                                st.fallback_value_tokens += nb;
                                st.fallback_pair_tokens += nb * 2;
                                *st.fallback_by_role.entry("WHITESPACE".into()).or_insert(0) += nb;
                            }
                        } else {
                            local.push(ri);
                            local.push(UNK_ID);
                            all_cacheable = false;
                        }
                    }
                } else if self.config.byte_fallback {
                    for &b in raw_val.as_bytes() {
                        let (rb, vb) = self.byte_pair_ids[b as usize];
                        local.push(rb);
                        local.push(vb);
                    }
                    if let Some(st) = stats.as_deref_mut() {
                        let nb = raw_val.as_bytes().len();
                        st.fallback_value_tokens += nb;
                        st.fallback_pair_tokens += nb * 2;
                        *st.fallback_by_role.entry("WHITESPACE".into()).or_insert(0) += nb;
                    }
                } else {
                    local.push(r_ws.unwrap_or(UNK_ID));
                    local.push(UNK_ID);
                    all_cacheable = false;
                }
            }
        } else {
            let r_id = self.r_to_id.get(concept).copied();
            let v_id = self.v_to_id.get(raw_val).copied();
            if self.config.split_subwords != SubwordPolicy::Always {
                if let (Some(ri), Some(vi)) = (r_id, v_id) {
                    local.push(ri);
                    local.push(vi);
                    if let Some(st) = stats.as_deref_mut() {
                        *st.role_counts.entry(concept.into()).or_insert(0) += 1;
                    }
                    if self.encode_pair_cache.len() < 65_536 {
                        self.encode_pair_cache.insert(key, local.clone());
                    }
                    out.extend_from_slice(&local);
                    return;
                }
            }
            if self.config.split_subwords != SubwordPolicy::Never && raw_val.len() > 3 {
                let subparts = self.expand_atom_pairs(concept, raw_val);
                if subparts.len() > 1 {
                    for (c2, v2) in subparts {
                        self.resolve_pair_into(c2, v2, &mut local, stats.as_deref_mut());
                    }
                    if self.encode_pair_cache.len() < 65_536 {
                        self.encode_pair_cache.insert(key, local.clone());
                    }
                    out.extend_from_slice(&local);
                    return;
                }
            }
            if let (Some(ri), Some(vi)) = (r_id, v_id) {
                local.push(ri);
                local.push(vi);
                if let Some(st) = stats.as_deref_mut() {
                    *st.role_counts.entry(concept.into()).or_insert(0) += 1;
                }
            } else if self.config.byte_fallback {
                for &b in raw_val.as_bytes() {
                    let (rb, vb) = self.byte_pair_ids[b as usize];
                    local.push(rb);
                    local.push(vb);
                }
                if let Some(st) = stats.as_deref_mut() {
                    let nb = raw_val.as_bytes().len();
                    st.fallback_value_tokens += nb;
                    st.fallback_pair_tokens += nb * 2;
                    *st.fallback_by_role.entry(concept.into()).or_insert(0) += nb;
                    if raw_val.len() <= 64 {
                        *st.fallback_by_val.entry(format!("{concept}:{raw_val}")).or_insert(0) += 1;
                    }
                }
            } else {
                local.push(r_id.unwrap_or(UNK_ID));
                local.push(UNK_ID);
                all_cacheable = false;
            }
        }

        out.extend_from_slice(&local);
        if all_cacheable && self.encode_pair_cache.len() < 65_536 {
            self.encode_pair_cache.insert(key, local);
        }
    }

    pub fn encode_text(&mut self, text: &str) -> Result<Vec<usize>, RtfError> {
        self.encode_text_inner(text, None, None, None)
    }

    pub fn encode_text_with_stats(&mut self, text: &str, stats: &mut EncodeStats) -> Result<Vec<usize>, RtfError> {
        self.encode_text_inner(text, None, None, Some(stats))
    }

    fn encode_text_inner(
        &mut self,
        text: &str,
        language: Option<&str>,
        filename: Option<&str>,
        mut stats: Option<&mut EncodeStats>,
    ) -> Result<Vec<usize>, RtfError> {
        if self.itos.is_empty() {
            return err("tokenizer is not fitted");
        }
        if self.config.kind == RtfKind::Char {
            let mut out: Vec<usize> = text
                .chars()
                .map(|c| {
                    let mut buf = [0u8; 4];
                    self.stoi.get(c.encode_utf8(&mut buf)).copied().unwrap_or(UNK_ID)
                })
                .collect();
            out.push(EOS_ID);
            return Ok(out);
        }
        let (lang_raw, atoms) =
            tokenize_atoms_v4(text, language, filename, self.config.preserve_whitespace);
        let lang = if self.config.domains.iter().any(|d| d == lang_raw) {
            lang_raw
        } else {
            self.config.domains.first().map(|s| s.as_str()).unwrap_or("english")
        };
        let t_id = self.t_to_id.get(domain_tag(lang)).copied().unwrap_or(UNK_ID);
        let mut out = Vec::with_capacity(atoms.len() * 2 + 2);
        out.push(t_id);
        for (concept, val) in atoms {
            self.resolve_pair_into(concept, val, &mut out, stats.as_deref_mut());
        }
        out.push(EOS_ID);
        if let Some(st) = stats {
            st.total_tokens += out.len();
            st.t_tokens += 1;
            st.eos_tokens += 1;
            let pairs = out.len().saturating_sub(2) / 2;
            st.r_tokens += pairs;
            st.v_tokens += pairs;
        }
        Ok(out)
    }

    pub fn encode_bytes(&mut self, data: &[u8]) -> Result<Vec<usize>, RtfError> {
        if self.itos.is_empty() {
            return err("tokenizer is not fitted");
        }
        if let Ok(text) = std::str::from_utf8(data) {
            return self.encode_text(text);
        }
        if !self.config.byte_fallback {
            return err("Non-UTF-8 raw bytes require byte_fallback=true");
        }
        let fallback_tag = self
            .config
            .domains
            .first()
            .map(|d| domain_tag(d))
            .unwrap_or("ENGLISH");
        let t_id = self
            .t_to_id
            .get("PYTHON")
            .or_else(|| self.t_to_id.get(fallback_tag))
            .copied()
            .unwrap_or(UNK_ID);
        let mut out = Vec::with_capacity(data.len() * 2 + 2);
        out.push(t_id);
        for &b in data {
            let (rb, vb) = self.byte_pair_ids[b as usize];
            out.push(rb);
            out.push(vb);
        }
        out.push(EOS_ID);
        Ok(out)
    }

    pub fn decode_bytes(&self, ids: &[usize], stop_at_eos: bool, strict: bool) -> Result<Vec<u8>, RtfError> {
        if self.itos.is_empty() {
            return err("tokenizer is not fitted");
        }
        let n = self.id_to_literal_bytes.len();
        let mut out = Vec::with_capacity(ids.len() * 2);

        if strict && self.config.kind == RtfKind::Char {
            // DEF-NEW-RTF-03 fix
            for (i, &idx) in ids.iter().enumerate() {
                if idx >= n {
                    return err(format!("token id out of range: {idx}"));
                }
                if idx == EOS_ID {
                    if stop_at_eos {
                        break;
                    }
                    return err(format!("unexpected EOS token at offset {i}"));
                }
                if idx == PAD_ID {
                    continue;
                }
                if idx == UNK_ID {
                    return err(format!("UNK token encountered under strict=true at offset {i}"));
                }
                if let Some(ref b) = self.id_to_literal_bytes[idx] {
                    out.extend_from_slice(b);
                }
            }
            return Ok(out);
        }

        if strict && self.config.kind != RtfKind::Char {
            let mut effective = Vec::with_capacity(ids.len());
            for &idx in ids {
                if idx >= n {
                    return err(format!("token id out of range: {idx}"));
                }
                if idx == EOS_ID && stop_at_eos {
                    break;
                }
                if idx == PAD_ID {
                    continue;
                }
                effective.push(idx);
            }
            let pos = if !effective.is_empty() && self.id_to_kind[effective[0]] == 2 {
                1
            } else {
                0
            };
            if (effective.len() - pos) % 2 != 0 {
                return err("Malformed RTF token stream: odd number of R/V positions");
            }
            let mut k = pos;
            while k < effective.len() {
                let rk = effective[k];
                let vk = effective[k + 1];
                if self.id_to_kind[rk] != 3 {
                    return err(format!("Malformed RTF pair at offset {k}: ({rk}, {vk})"));
                }
                // DEF-NEW-RTF-01 fix
                if vk == UNK_ID && !self.config.byte_fallback {
                    out.extend_from_slice(b"<unk>");
                    k += 2;
                    continue;
                }
                if self.id_to_kind[vk] != 4 {
                    return err(format!("Malformed RTF pair at offset {k}: ({rk}, {vk})"));
                }
                if rk as isize == self.r_byte_id {
                    match self.id_to_byte_val[vk] {
                        Some(bv) => out.push(bv),
                        None => return err(format!("Missing byte payload at value id {vk}")),
                    }
                } else if rk as isize == self.r_ws_id {
                    match self.id_to_ws_bytes[vk] {
                        Some(ref wb) => out.extend_from_slice(wb),
                        None => return err(format!("Missing ws payload at value id {vk}")),
                    }
                } else {
                    match self.id_to_literal_bytes[vk] {
                        Some(ref lb) => out.extend_from_slice(lb),
                        None => return err(format!("Missing literal payload at value id {vk}")),
                    }
                }
                k += 2;
            }
            return Ok(out);
        }

        // Fast single pass preserving role-disambiguated collision safety
        let r_byte = self.r_byte_id;
        let r_ws = self.r_ws_id;
        let mut prev_r: isize = -1;
        for &idx in ids {
            if idx >= n {
                if strict {
                    return err(format!("token id out of range: {idx}"));
                }
                continue;
            }
            match self.id_to_kind[idx] {
                1 => {
                    if stop_at_eos {
                        break;
                    }
                    prev_r = -1;
                }
                3 => prev_r = idx as isize,
                4 => {
                    if prev_r == r_byte {
                        if let Some(bv) = self.id_to_byte_val[idx] {
                            out.push(bv);
                        }
                    } else if prev_r == r_ws {
                        if let Some(ref wb) = self.id_to_ws_bytes[idx] {
                            out.extend_from_slice(wb);
                        }
                    } else if let Some(ref lb) = self.id_to_literal_bytes[idx] {
                        out.extend_from_slice(lb);
                    }
                    prev_r = -1;
                }
                _ => prev_r = -1,
            }
        }
        Ok(out)
    }

    pub fn decode_source(&self, ids: &[usize], stop_at_eos: bool, strict: bool) -> Result<String, RtfError> {
        let raw = self.decode_bytes(ids, stop_at_eos, strict)?;
        String::from_utf8(raw).map_err(|e| RtfError(format!("UTF-8 decode error: {e}")))
    }

    pub fn validate(&self) -> Vec<(&'static str, bool)> {
        let ok_sp = SPECIALS
            .iter()
            .enumerate()
            .all(|(i, &s)| self.stoi.get(s) == Some(&i) && self.itos.get(i).map(|x| x.as_str()) == Some(s));
        let contig = self.stoi.len() == self.itos.len()
            && self.itos.iter().enumerate().all(|(i, s)| self.stoi.get(s) == Some(&i));
        let ok_cap = self.config.max_vocab.map(|mv| self.itos.len() <= mv).unwrap_or(true);
        let mut res = vec![("V01", ok_sp), ("V02", contig), ("V03_MAX_VOCAB", ok_cap)];
        if self.config.kind != RtfKind::Char {
            let ok_trv = self
                .itos
                .iter()
                .all(|s| s.starts_with("T:") || s.starts_with("R:") || s.starts_with("V:") || SPECIALS.contains(&s.as_str()));
            res.push(("V04_TRV", ok_trv));
        }
        if self.config.byte_fallback {
            res.push(("V05_BYTES256", self.byte_pair_ids.len() == 256));
        }
        res
    }

    pub fn save<P: AsRef<Path>>(&self, path: P) -> Result<(), RtfError> {
        if self.itos.is_empty() {
            return err("tokenizer is not fitted");
        }
        let mut payload = SnapshotPayload {
            format: "rtf-tokenizer-snapshot".into(),
            format_version: 4,
            package_version: VERSION.into(),
            kind: self.config.kind,
            domains: self.config.domains.clone(),
            config: SnapshotConfig {
                min_freq: self.config.min_freq,
                max_vocab: self.config.max_vocab,
                byte_fallback: self.config.byte_fallback,
                preserve_whitespace: self.config.preserve_whitespace,
                split_subwords: self.config.split_subwords,
            },
            itos: self.itos.clone(),
            sha256: None,
        };
        let canon = serde_json::to_value(&payload).map_err(|e| RtfError(e.to_string()))?;
        let canon_str = canonical_json(&canon);
        let mut h = Sha256::new();
        h.update(canon_str.as_bytes());
        payload.sha256 = Some(hex_encode(&h.finalize()));

        let text = serde_json::to_string(&payload).map_err(|e| RtfError(e.to_string()))?;
        if let Some(parent) = path.as_ref().parent() {
            fs::create_dir_all(parent).map_err(|e| RtfError(e.to_string()))?;
        }
        fs::write(path, text).map_err(|e| RtfError(e.to_string()))
    }

    pub fn load<P: AsRef<Path>>(path: P) -> Result<Self, RtfError> {
        let raw = fs::read_to_string(path).map_err(|e| RtfError(e.to_string()))?;
        let mut val: serde_json::Value = serde_json::from_str(&raw).map_err(|e| RtfError(e.to_string()))?;
        if let Some(obj) = val.as_object_mut() {
            if let Some(exp_v) = obj.remove("sha256") {
                let exp = exp_v.as_str().unwrap_or("");
                let canon = canonical_json(&serde_json::Value::Object(obj.clone()));
                let mut h = Sha256::new();
                h.update(canon.as_bytes());
                let got = hex_encode(&h.finalize());
                if exp != got {
                    return err("RTF snapshot SHA-256 mismatch!");
                }
            }
        }
        let payload: SnapshotPayload = serde_json::from_value(val).map_err(|e| RtfError(e.to_string()))?;
        let unique: HashSet<&String> = payload.itos.iter().collect();
        if unique.len() != payload.itos.len() {
            return err("Corrupt snapshot: duplicate symbols in itos");
        }
        let mut tok = Self::new(RtfConfig {
            kind: payload.kind,
            domains: payload.domains,
            min_freq: payload.config.min_freq,
            max_vocab: payload.config.max_vocab,
            byte_fallback: payload.config.byte_fallback,
            preserve_whitespace: payload.config.preserve_whitespace,
            split_subwords: payload.config.split_subwords,
        })?;
        tok.stoi = payload.itos.iter().enumerate().map(|(i, s)| (s.clone(), i)).collect();
        tok.itos = payload.itos;
        tok.rebuild_fast_tables()?;
        let fails: Vec<_> = tok.validate().into_iter().filter(|(_, ok)| !ok).collect();
        if !fails.is_empty() {
            return err(format!("Snapshot failed validation invariants: {fails:?}"));
        }
        Ok(tok)
    }
}

fn canonical_json(v: &serde_json::Value) -> String {
    match v {
        serde_json::Value::Object(map) => {
            let sorted: BTreeMap<&String, &serde_json::Value> = map.iter().collect();
            let mut s = String::from("{");
            for (i, (k, val)) in sorted.into_iter().enumerate() {
                if i > 0 {
                    s.push(',');
                }
                s.push_str(&serde_json::to_string(k).unwrap());
                s.push(':');
                s.push_str(&canonical_json(val));
            }
            s.push('}');
            s
        }
        serde_json::Value::Array(arr) => {
            let mut s = String::from("[");
            for (i, val) in arr.iter().enumerate() {
                if i > 0 {
                    s.push(',');
                }
                s.push_str(&canonical_json(val));
            }
            s.push(']');
            s
        }
        other => serde_json::to_string(other).unwrap(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_byte_exact_and_adversarial() {
        let corpus = vec![
            "def add(a, b):\n    return a + b\n".to_string(),
            "x = 42  # total\n".to_string(),
        ];
        let mut tok = RTFTokenizerV4::new(RtfConfig { min_freq: 1, ..Default::default() }).unwrap();
        tok.fit_texts(&corpus).unwrap();
        let samples = [
            "def mul(x, y):\n    # café\x00test\n    WS_20 = 1\r\n\x0c\x0b    return x * y\n",
            "B_00 R:UTF8_BYTE V:B_ff T:PYTHON",
            "é🚀\n        indented_snake_case_var := 0xFF",
        ];
        for s in samples {
            let ids = tok.encode_text(s).unwrap();
            let back = tok.decode_bytes(&ids, true, true).unwrap();
            assert_eq!(back, s.as_bytes());
        }
        let raw = b"\xff\x00\xfe\x01\x80";
        let rids = tok.encode_bytes(raw).unwrap();
        assert_eq!(tok.decode_bytes(&rids, true, true).unwrap(), raw);
    }

    #[test]
    fn test_patch_041_fixes() {
        // DEF-NEW-RTF-01: byte_fallback=False strict UNK
        let mut t1 = RTFTokenizerV4::new(RtfConfig {
            min_freq: 10,
            byte_fallback: false,
            ..Default::default()
        })
        .unwrap();
        t1.fit_texts(&["hello".to_string()]).unwrap();
        let ids = t1.encode_text("unseen_xyz").unwrap();
        // Splits into ["unseen", "_", "xyz"], all unseen under min_freq=10 & byte_fallback=false
        assert_eq!(t1.decode_bytes(&ids, true, true).unwrap(), b"<unk><unk><unk>");
        let ids_single = t1.encode_text("xyz").unwrap();
        assert_eq!(t1.decode_bytes(&ids_single, true, true).unwrap(), b"<unk>");

        // DEF-NEW-RTF-03: char strict rejects UNK
        let mut t2 = RTFTokenizerV4::new(RtfConfig {
            kind: RtfKind::Char,
            ..Default::default()
        })
        .unwrap();
        t2.fit_texts(&["abc".to_string()]).unwrap();
        let cids = t2.encode_text("axz").unwrap();
        assert!(t2.decode_bytes(&cids, true, true).is_err());

        // DEF-NEW-RTF-04: domains subset & char max_vocab<3
        assert!(RTFTokenizerV4::new(RtfConfig {
            kind: RtfKind::Char,
            max_vocab: Some(2),
            ..Default::default()
        })
        .is_err());
        let mut t3 = RTFTokenizerV4::new(RtfConfig {
            domains: vec!["math".into()],
            max_vocab: Some(282),
            ..Default::default()
        })
        .unwrap();
        t3.fit_texts(&["1 + 2 = 3".to_string()]).unwrap();
        assert!(t3.vocab_size() <= 282);
    }

    #[test]
    fn test_subword_splitter_camel_snake() {
        assert_eq!(split_subwords_exact("HTTPServerError"), vec!["HTTP", "Server", "Error"]);
        assert_eq!(split_subwords_exact("get_user_id"), vec!["get", "_", "user", "_", "id"]);
        assert_eq!(split_subwords_exact("XML2JSON"), vec!["XML", "2", "JSON"]);
    }
}
