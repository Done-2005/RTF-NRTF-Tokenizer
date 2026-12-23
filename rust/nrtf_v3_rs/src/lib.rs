//! Independent Rust implementation of NRTF clean-room prototype v0.3.1*
//! (`NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1`).
//! Strictly separate from RTF (zero RTF [T, R, V] dependencies).
//! Includes `0.3.1*` edge fixes (`DEF-NEW-NRTF-01..03`) and Python v3 JSON compatibility.

use regex::Regex;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::fmt;
use std::fs;
use std::path::Path;
use std::sync::OnceLock;

pub const VERSION: &str = "0.3.1";
pub const CANONICAL_STATUS: &str = "NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1";
pub const SPECIAL_TOKENS: [&str; 3] = ["<pad>", "<unk>", "<eos>"];
pub const PAD: usize = 0;
pub const UNK: usize = 1;
pub const EOS: usize = 2;
const ESCAPE_PREFIX: &str = "<esc>:";
const FORMAT_NAME: &str = "nrtf-cleanroom-v3-snapshot";
const SNAPSHOT_VERSION: u32 = 3;

const CORE_WS_SEED: [&str; 21] = [
    " ", "\n", "  ", "    ", "        ", "            ", "                ", "\t", "\r\n", "\n    ",
    "\n        ", "\n            ", "\n                ", "==", "!=", "<=", ">=", ":=", "->",
    "**", "//",
];

#[derive(Debug, Clone)]
pub struct TokenizerError(pub String);

impl fmt::Display for TokenizerError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for TokenizerError {}

fn err<T>(msg: impl Into<String>) -> Result<T, TokenizerError> {
    Err(TokenizerError(msg.into()))
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum NrtfMode {
    #[serde(rename = "exact_byte_fallback")]
    ExactByteFallback,
    #[serde(rename = "legacy_ws_nfc")]
    LegacyWsNfc,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum UnknownPolicy {
    #[serde(rename = "byte_fallback")]
    ByteFallback,
    #[serde(rename = "unk")]
    Unk,
    #[serde(rename = "error")]
    Error,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AwwTokenizerConfigV3 {
    pub mode: NrtfMode,
    pub min_freq: usize,
    pub max_vocab_size: Option<usize>,
    pub unknown_policy: UnknownPolicy,
    pub subword_fallback: bool,
    pub canonical_status: String,
}

impl Default for AwwTokenizerConfigV3 {
    fn default() -> Self {
        Self {
            mode: NrtfMode::ExactByteFallback,
            min_freq: 2,
            max_vocab_size: Some(8192),
            unknown_policy: UnknownPolicy::ByteFallback,
            subword_fallback: true,
            canonical_status: CANONICAL_STATUS.into(),
        }
    }
}

impl AwwTokenizerConfigV3 {
    pub fn validate(&self) -> Result<(), TokenizerError> {
        if self.min_freq < 1 {
            return err("min_freq must be >= 1");
        }
        let min_req = SPECIAL_TOKENS.len()
            + if self.unknown_policy == UnknownPolicy::ByteFallback {
                256
            } else {
                0
            };
        if let Some(mv) = self.max_vocab_size {
            if mv < min_req {
                return err(format!("max_vocab_size must be >= {min_req}"));
            }
        }
        Ok(())
    }
}

#[derive(Debug, Clone, Default)]
pub struct NrtfEncodeStats {
    pub total_tokens: usize,
    pub direct_span_hits: usize,
    pub subchunk_hits: usize,
    pub byte_fallback_tokens: usize,
    pub ws_span_hits: usize,
    pub eos_tokens: usize,
    pub fallback_by_class: HashMap<String, usize>,
    pub top_missed_spans: HashMap<String, usize>,
}

fn span_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(concat!(
            r"(?s)\n                |\n            |\n        |\n    |",
            r"                |            |        |    |  |",
            r"\r\n|\n|\t| |",
            r"==|!=|<=|>=|:=|->|\*\*|//|",
            r"[A-Za-z_][A-Za-z0-9_]*|",
            r"\d+|",
            r"\s+|",
            r"[^\sA-Za-z0-9_]",
        ))
        .expect("valid _SPAN_RE")
    })
}

fn is_word_byte(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b'_'
}

/// Exact hand-coded equivalent of Python `_SUBCHUNK_RE`:
/// `r"[A-Z]+(?=[A-Z][a-z]|_|\d|\b)|[A-Z]?[a-z0-9]+|_+|[0-9]+|."`
pub fn subchunk_exact(value: &str) -> Vec<&str> {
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
            let mut matched = None;
            let mut k = j;
            while k > i {
                let ok = if k == n {
                    true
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
            if i + 1 < n && (b[i + 1].is_ascii_lowercase() || b[i + 1].is_ascii_digit()) {
                let mut e = i + 2;
                while e < n && (b[e].is_ascii_lowercase() || b[e].is_ascii_digit()) {
                    e += 1;
                }
                out.push(&value[i..e]);
                i = e;
                continue;
            }
            out.push(&value[i..i + 1]);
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
            let ch_len = value[i..].chars().next().map(|c| c.len_utf8()).unwrap_or(1);
            out.push(&value[i..i + ch_len]);
            i += ch_len;
        }
    }
    out
}

#[inline]
fn escape_if_needed(sp: &str) -> std::borrow::Cow<'_, str> {
    if sp.starts_with('<')
        && (SPECIAL_TOKENS.contains(&sp) || sp.starts_with("<0x") || sp.starts_with(ESCAPE_PREFIX))
    {
        let mut s = String::with_capacity(ESCAPE_PREFIX.len() + sp.len());
        s.push_str(ESCAPE_PREFIX);
        s.push_str(sp);
        std::borrow::Cow::Owned(s)
    } else {
        std::borrow::Cow::Borrowed(sp)
    }
}

fn classify_miss(raw: &str) -> &'static str {
    if raw.is_empty() {
        "empty"
    } else if !raw.is_ascii() {
        "non_ascii"
    } else if raw.chars().all(char::is_whitespace) {
        "whitespace"
    } else if raw.bytes().all(|b| b.is_ascii_digit()) {
        "digits"
    } else if raw.as_bytes()[0].is_ascii_alphabetic() || raw.as_bytes()[0] == b'_' {
        "identifier_or_word"
    } else {
        "symbol_or_punct"
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct SnapshotV3 {
    format: String,
    snapshot_version: u32,
    package_version: String,
    canonical_status: String,
    config: AwwTokenizerConfigV3,
    itos: Vec<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    sha256: Option<String>,
}

pub struct AwwCleanroomTokenizerV3 {
    pub config: AwwTokenizerConfigV3,
    token_to_id: HashMap<String, usize>,
    id_to_token: Vec<String>,
    id_to_bytes: Vec<Vec<u8>>,
    byte_ids: [usize; 256],
    has_all_bytes: bool,
    encode_span_cache: HashMap<String, Vec<usize>>,
    fitted: bool,
}

impl AwwCleanroomTokenizerV3 {
    pub fn new(config: AwwTokenizerConfigV3) -> Result<Self, TokenizerError> {
        config.validate()?;
        Ok(Self {
            config,
            token_to_id: HashMap::new(),
            id_to_token: Vec::new(),
            id_to_bytes: Vec::new(),
            byte_ids: [0; 256],
            has_all_bytes: false,
            encode_span_cache: HashMap::new(),
            fitted: false,
        })
    }

    pub fn vocab_size(&self) -> usize {
        self.id_to_token.len()
    }

    pub fn id_to_token(&self) -> &[String] {
        &self.id_to_token
    }

    fn set_vocab(&mut self, ordered: Vec<String>) -> Result<(), TokenizerError> {
        if ordered.is_empty() {
            return err("vocab must be non-empty");
        }
        if let Some(mv) = self.config.max_vocab_size {
            if ordered.len() > mv {
                return err(format!("vocab size {} exceeds max_vocab_size={mv}", ordered.len()));
            }
        }
        for (i, &sp) in SPECIAL_TOKENS.iter().enumerate() {
            if ordered.get(i).map(|s| s.as_str()) != Some(sp) {
                return err(format!("special token mismatch at index {i}: expected {sp:?}"));
            }
        }
        let mut t2i = HashMap::with_capacity(ordered.len());
        let mut bytes_table = Vec::with_capacity(ordered.len());
        for (idx, tok) in ordered.iter().enumerate() {
            if t2i.insert(tok.clone(), idx).is_some() {
                return err(format!("duplicate token {tok:?}"));
            }
            if idx < SPECIAL_TOKENS.len() {
                bytes_table.push(Vec::new());
            } else if tok.len() == 6 && tok.starts_with("<0x") && tok.ends_with('>') {
                // DEF-NEW-NRTF-02 fix: wrap corrupt hex in TokenizerError
                let bv = u8::from_str_radix(&tok[3..5], 16)
                    .map_err(|_| TokenizerError(format!("invalid byte token hex: {tok:?}")))?;
                bytes_table.push(vec![bv]);
            } else if let Some(rest) = tok.strip_prefix(ESCAPE_PREFIX) {
                bytes_table.push(rest.as_bytes().to_vec());
            } else {
                bytes_table.push(tok.as_bytes().to_vec());
            }
        }

        let mut byte_ids = [0usize; 256];
        let mut found = 0usize;
        for b in 0..=255u8 {
            let key = format!("<0x{b:02x}>");
            if let Some(&bid) = t2i.get(&key) {
                byte_ids[b as usize] = bid;
                found += 1;
            }
        }
        if self.config.unknown_policy == UnknownPolicy::ByteFallback && found != 256 {
            return err("unknown_policy='byte_fallback' requires complete 256 <0x00>..<0xFF> tokens");
        }
        self.token_to_id = t2i;
        self.id_to_token = ordered;
        self.id_to_bytes = bytes_table;
        self.byte_ids = byte_ids;
        self.has_all_bytes = found == 256;
        self.encode_span_cache.clear();
        self.fitted = true;
        Ok(())
    }

    pub fn fit(&mut self, texts: &[String]) -> Result<(), TokenizerError> {
        let mut counts: HashMap<String, usize> = HashMap::new();
        let re = span_re();
        for t in texts {
            let spans: Vec<&str> = match self.config.mode {
                NrtfMode::LegacyWsNfc => t.split_whitespace().collect(),
                NrtfMode::ExactByteFallback => re.find_iter(t).map(|m| m.as_str()).collect(),
            };
            for s in spans {
                let sp = escape_if_needed(s);
                if SPECIAL_TOKENS.contains(&sp.as_ref()) {
                    continue;
                }
                *counts.entry(sp.to_string()).or_insert(0) += 1;
                if self.config.subword_fallback
                    && sp.len() > 4
                    && (sp.contains('_') || sp.chars().skip(1).any(char::is_uppercase))
                    && !sp.starts_with(ESCAPE_PREFIX)
                {
                    let chunks = subchunk_exact(&sp);
                    if chunks.len() > 1 && chunks.iter().map(|c| c.len()).sum::<usize>() == sp.len() {
                        for ch in chunks {
                            *counts.entry(escape_if_needed(ch).into_owned()).or_insert(0) += 1;
                        }
                    }
                }
            }
        }

        let mut base: Vec<String> = SPECIAL_TOKENS.iter().map(|s| (*s).to_string()).collect();
        let mut base_set: HashSet<String> = base.iter().cloned().collect();
        if self.config.mode == NrtfMode::ExactByteFallback
            || self.config.unknown_policy == UnknownPolicy::ByteFallback
        {
            for b in 0..=255u8 {
                let bt = format!("<0x{b:02x}>");
                if base_set.insert(bt.clone()) {
                    base.push(bt);
                }
            }
        }
        // DEF-NEW-NRTF-01 fix: gate _CORE_WS_SEED insertion by max_vocab_size
        if self.config.mode == NrtfMode::ExactByteFallback {
            for &ws in &CORE_WS_SEED {
                if let Some(mv) = self.config.max_vocab_size {
                    if base.len() >= mv {
                        break;
                    }
                }
                if base_set.insert(ws.to_string()) {
                    base.push(ws.to_string());
                }
            }
        }

        let mut cands: Vec<(String, usize)> = counts
            .into_iter()
            .filter(|(tok, cnt)| !base_set.contains(tok) && *cnt >= self.config.min_freq)
            .collect();
        cands.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        if let Some(mv) = self.config.max_vocab_size {
            cands.truncate(mv.saturating_sub(base.len()));
        }
        base.extend(cands.into_iter().map(|(tok, _)| tok));
        self.set_vocab(base)
    }

    fn resolve_miss(&mut self, sp: &str, out: &mut Vec<usize>, mut stats: Option<&mut NrtfEncodeStats>) -> Result<(), TokenizerError> {
        if stats.is_none() {
            if let Some(cached) = self.encode_span_cache.get(sp) {
                out.extend_from_slice(cached);
                return Ok(());
            }
        }
        let is_esc = sp.starts_with(ESCAPE_PREFIX);
        let raw_sp = if is_esc { &sp[ESCAPE_PREFIX.len()..] } else { sp };
        let pol = self.config.unknown_policy;
        let mut seq = Vec::with_capacity(8);

        if self.config.subword_fallback && !is_esc && raw_sp.len() > 3 && !raw_sp.chars().all(char::is_whitespace) {
            let chunks = subchunk_exact(raw_sp);
            if chunks.len() > 1 && chunks.iter().map(|c| c.len()).sum::<usize>() == raw_sp.len() {
                for ch in chunks {
                    let csp = escape_if_needed(ch);
                    if let Some(&cid) = self.token_to_id.get(csp.as_ref()) {
                        seq.push(cid);
                        if let Some(st) = stats.as_deref_mut() {
                            st.subchunk_hits += 1;
                        }
                    } else if pol == UnknownPolicy::ByteFallback {
                        for &bv in ch.as_bytes() {
                            seq.push(self.byte_ids[bv as usize]);
                        }
                        if let Some(st) = stats.as_deref_mut() {
                            let nb = ch.as_bytes().len();
                            st.byte_fallback_tokens += nb;
                            *st.fallback_by_class.entry(classify_miss(ch).into()).or_insert(0) += nb;
                        }
                    } else if pol == UnknownPolicy::Unk {
                        seq.push(UNK);
                    } else {
                        return err(format!("unknown subchunk under error policy: {ch:?}"));
                    }
                }
                out.extend_from_slice(&seq);
                if self.encode_span_cache.len() < 65_536 {
                    self.encode_span_cache.insert(sp.to_string(), seq);
                }
                return Ok(());
            }
        }

        match pol {
            UnknownPolicy::ByteFallback => {
                for &bv in raw_sp.as_bytes() {
                    seq.push(self.byte_ids[bv as usize]);
                }
                if let Some(st) = stats.as_deref_mut() {
                    let nb = raw_sp.as_bytes().len();
                    st.byte_fallback_tokens += nb;
                    *st.fallback_by_class.entry(classify_miss(raw_sp).into()).or_insert(0) += nb;
                    if raw_sp.len() <= 64 {
                        *st.top_missed_spans.entry(raw_sp.to_string()).or_insert(0) += 1;
                    }
                }
                out.extend_from_slice(&seq);
                if self.encode_span_cache.len() < 65_536 {
                    self.encode_span_cache.insert(sp.to_string(), seq);
                }
                Ok(())
            }
            UnknownPolicy::Unk => {
                out.push(UNK);
                Ok(())
            }
            UnknownPolicy::Error => err(format!("unknown token under error policy: {sp:?}")),
        }
    }

    pub fn encode(&mut self, text: &str, add_eos: bool) -> Result<Vec<usize>, TokenizerError> {
        self.encode_inner(text, add_eos, None)
    }

    pub fn encode_with_stats(&mut self, text: &str, add_eos: bool, stats: &mut NrtfEncodeStats) -> Result<Vec<usize>, TokenizerError> {
        self.encode_inner(text, add_eos, Some(stats))
    }

    fn encode_inner(&mut self, text: &str, add_eos: bool, mut stats: Option<&mut NrtfEncodeStats>) -> Result<Vec<usize>, TokenizerError> {
        if !self.fitted {
            return err("tokenizer is not fitted");
        }
        let mut ids = Vec::with_capacity(text.len() / 2 + 2);
        if self.config.mode == NrtfMode::LegacyWsNfc {
            for s in text.split_whitespace() {
                if let Some(&tid) = self.token_to_id.get(s) {
                    ids.push(tid);
                } else {
                    self.resolve_miss(s, &mut ids, stats.as_deref_mut())?;
                }
            }
        } else {
            let re = span_re();
            for m in re.find_iter(text) {
                let s = m.as_str();
                let sp = escape_if_needed(s);
                if let Some(&tid) = self.token_to_id.get(sp.as_ref()) {
                    ids.push(tid);
                    if let Some(st) = stats.as_deref_mut() {
                        st.direct_span_hits += 1;
                        if s.chars().all(char::is_whitespace) {
                            st.ws_span_hits += 1;
                        }
                    }
                } else {
                    let owned = sp.into_owned();
                    self.resolve_miss(&owned, &mut ids, stats.as_deref_mut())?;
                }
            }
        }
        if add_eos {
            ids.push(EOS);
            if let Some(st) = stats.as_deref_mut() {
                st.eos_tokens += 1;
            }
        }
        if let Some(st) = stats {
            st.total_tokens += ids.len();
        }
        Ok(ids)
    }

    pub fn encode_bytes(&mut self, data: &[u8], add_eos: bool) -> Result<Vec<usize>, TokenizerError> {
        if !self.fitted {
            return err("tokenizer is not fitted");
        }
        if let Ok(text) = std::str::from_utf8(data) {
            return self.encode(text, add_eos);
        }
        if self.config.unknown_policy != UnknownPolicy::ByteFallback || !self.has_all_bytes {
            return err("Non-UTF-8 raw bytes require unknown_policy='byte_fallback'");
        }
        let mut out = Vec::with_capacity(data.len() + 1);
        for &bv in data {
            out.push(self.byte_ids[bv as usize]);
        }
        if add_eos {
            out.push(EOS);
        }
        Ok(out)
    }

    pub fn decode_bytes(&self, ids: &[usize], skip_special: bool, stop_at_eos: bool, on_unk_strict: bool) -> Result<Vec<u8>, TokenizerError> {
        if !self.fitted {
            return err("tokenizer is not fitted");
        }
        if self.config.mode == NrtfMode::LegacyWsNfc {
            return Ok(self.decode(ids, skip_special, stop_at_eos, on_unk_strict)?.into_bytes());
        }
        let i2b = &self.id_to_bytes;
        let vsize = i2b.len();
        let mut out = Vec::with_capacity(ids.len() * 3);
        for &idx in ids {
            if idx >= vsize {
                return err(format!("id out of range: {idx}"));
            }
            if idx == EOS && stop_at_eos {
                break;
            }
            if idx == UNK {
                if on_unk_strict && !skip_special {
                    return err("UNK encountered with on_unk='strict'");
                }
                if !skip_special {
                    out.extend_from_slice("\u{FFFD}".as_bytes());
                }
                continue;
            }
            if idx < 3 && skip_special {
                continue;
            }
            out.extend_from_slice(&i2b[idx]);
        }
        Ok(out)
    }

    pub fn decode(&self, ids: &[usize], skip_special: bool, stop_at_eos: bool, on_unk_strict: bool) -> Result<String, TokenizerError> {
        if !self.fitted {
            return err("tokenizer is not fitted");
        }
        let vsize = self.id_to_token.len();
        if self.config.mode == NrtfMode::LegacyWsNfc {
            let mut out = Vec::new();
            for &idx in ids {
                if idx >= vsize {
                    return err(format!("id out of range: {idx}"));
                }
                if idx == EOS && stop_at_eos {
                    break;
                }
                // DEF-NEW-NRTF-03 fix
                if idx == UNK && !skip_special && on_unk_strict {
                    return err("UNK encountered under on_unk='strict'");
                }
                if skip_special && idx < 3 {
                    continue;
                }
                out.push(self.id_to_token[idx].as_str());
            }
            return Ok(out.join(" "));
        }
        let mut buf: Vec<u8> = Vec::with_capacity(ids.len() * 3);
        let mut parts: Vec<String> = Vec::new();
        for &idx in ids {
            if idx >= vsize {
                return err(format!("id out of range: {idx}"));
            }
            if idx == EOS {
                if stop_at_eos {
                    break;
                }
                if !skip_special {
                    parts.push(String::from_utf8(std::mem::take(&mut buf)).map_err(|e| TokenizerError(e.to_string()))?);
                    parts.push("<eos>".into());
                }
                continue;
            }
            if idx == PAD {
                if !skip_special {
                    parts.push(String::from_utf8(std::mem::take(&mut buf)).map_err(|e| TokenizerError(e.to_string()))?);
                    parts.push("<pad>".into());
                }
                continue;
            }
            if idx == UNK {
                if !skip_special {
                    if on_unk_strict {
                        return err("UNK encountered under on_unk='strict'");
                    }
                    parts.push(String::from_utf8(std::mem::take(&mut buf)).map_err(|e| TokenizerError(e.to_string()))?);
                    parts.push("\u{FFFD}".into());
                }
                continue;
            }
            buf.extend_from_slice(&self.id_to_bytes[idx]);
        }
        if !buf.is_empty() {
            parts.push(String::from_utf8(buf).map_err(|e| TokenizerError(e.to_string()))?);
        }
        Ok(parts.concat())
    }

    pub fn save<P: AsRef<Path>>(&self, path: P) -> Result<(), TokenizerError> {
        if !self.fitted {
            return err("tokenizer is not fitted");
        }
        let mut snap = SnapshotV3 {
            format: FORMAT_NAME.into(),
            snapshot_version: SNAPSHOT_VERSION,
            package_version: VERSION.into(),
            canonical_status: CANONICAL_STATUS.into(),
            config: self.config.clone(),
            itos: self.id_to_token.clone(),
            sha256: None,
        };
        let canon = canonical_json(&serde_json::to_value(&snap).map_err(|e| TokenizerError(e.to_string()))?);
        let mut h = Sha256::new();
        h.update(canon.as_bytes());
        snap.sha256 = Some(hex_encode(&h.finalize()));
        if let Some(parent) = path.as_ref().parent() {
            fs::create_dir_all(parent).map_err(|e| TokenizerError(e.to_string()))?;
        }
        let text = serde_json::to_string(&snap).map_err(|e| TokenizerError(e.to_string()))?;
        fs::write(path, text).map_err(|e| TokenizerError(e.to_string()))
    }

    pub fn load<P: AsRef<Path>>(path: P) -> Result<Self, TokenizerError> {
        let raw = fs::read_to_string(path).map_err(|e| TokenizerError(e.to_string()))?;
        let mut val: serde_json::Value = serde_json::from_str(&raw).map_err(|e| TokenizerError(e.to_string()))?;
        if let Some(obj) = val.as_object_mut() {
            if let Some(exp_v) = obj.remove("sha256") {
                let exp = exp_v.as_str().unwrap_or("");
                let canon = canonical_json(&serde_json::Value::Object(obj.clone()));
                let mut h = Sha256::new();
                h.update(canon.as_bytes());
                if hex_encode(&h.finalize()) != exp {
                    return err("NRTF snapshot SHA-256 mismatch!");
                }
            }
        }
        let snap: SnapshotV3 = serde_json::from_value(val).map_err(|e| TokenizerError(e.to_string()))?;
        // DEF-NEW-NRTF-02 fix: validate config on load()
        snap.config.validate()?;
        let mut tok = Self::new(snap.config)?;
        tok.set_vocab(snap.itos)?;
        Ok(tok)
    }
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
        let mut tok = AwwCleanroomTokenizerV3::new(AwwTokenizerConfigV3 {
            min_freq: 1,
            max_vocab_size: Some(512),
            ..Default::default()
        })
        .unwrap();
        tok.fit(&corpus).unwrap();
        let samples = [
            "def mul(x, y):\n    # café\x00test\n    return x * y\n",
            "<0x41> <esc>:<0x00> <pad> <eos> <unk>",
            "        HTTPServerError_2 := a // b ** 2 -> None\r\n",
        ];
        for s in samples {
            let ids = tok.encode(s, true).unwrap();
            assert_eq!(tok.decode_bytes(&ids, true, true, true).unwrap(), s.as_bytes());
            assert_eq!(tok.decode(&ids, true, true, true).unwrap(), s);
        }
        let raw = b"\xff\x00\xfe\x80";
        let rids = tok.encode_bytes(raw, true).unwrap();
        assert_eq!(tok.decode_bytes(&rids, true, true, true).unwrap(), raw);
    }

    #[test]
    fn test_patch_031_fixes() {
        // DEF-NEW-NRTF-01: max_vocab_size 259..=279
        for mv in 259..=280 {
            let mut t = AwwCleanroomTokenizerV3::new(AwwTokenizerConfigV3 {
                min_freq: 1,
                max_vocab_size: Some(mv),
                ..Default::default()
            })
            .unwrap();
            t.fit(&["def foo():\n    return 1\n".to_string()]).unwrap();
            assert!(t.vocab_size() <= mv, "mv={mv} actual={}", t.vocab_size());
        }
        // DEF-NEW-NRTF-03: legacy on_unk='strict'
        let mut tl = AwwCleanroomTokenizerV3::new(AwwTokenizerConfigV3 {
            mode: NrtfMode::LegacyWsNfc,
            min_freq: 1,
            max_vocab_size: Some(512),
            unknown_policy: UnknownPolicy::Unk,
            ..Default::default()
        })
        .unwrap();
        tl.fit(&["hello world".to_string()]).unwrap();
        let ids = tl.encode("hello unseen", false).unwrap();
        assert!(tl.decode(&ids, false, true, true).is_err());
    }
}
