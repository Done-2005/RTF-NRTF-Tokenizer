"""Controlled Full-Scale Python Benchmark: RTF 0.4.1 / NRTF 0.3.1* / BPE_2K.

Compares against frozen Rust reference baseline:
  RTF_NRTF_RUST_BPE_BENCHMARK_001

Preserves all existing source code, historical Phase 6/7/8/10 evidence,
and frozen Rust benchmark files 100% unmodified.
Single-threaded per-document loop, warmup=2, repeats=10, decimal MB/s.
Python GC remains at its default enabled state during primary timing.
"""
from __future__ import annotations

import csv
import gc
import hashlib
import importlib.metadata
import json
import os
import pickle
import platform
import statistics
import struct
import sys
import time
from collections import Counter
from pathlib import Path

# --- Paths (read-only inputs) ---
WS = Path(r"C:\Users\Done m s\RTF-V5")
REPO = Path(r"C:\Users\Done m s\RTF-FINAL-GITHUB-REPRODUCTION\RTF-NRTF-Tokenizer")
DS_ROOT = WS / "TBAF_PHASE6_CONFIRMATORY_VALIDATION_001" / "datasets_prepared"
P6_CACHE = WS / "TBAF_PHASE6_CONFIRMATORY_VALIDATION_001" / "cache"
RUST_REF = WS / "RTF_NRTF_RUST_BPE_BENCHMARK_001"
OUT_DIR = WS / "RTF_NRTF_PYTHON_BPE_BENCHMARK_001"

RTF_SRC = REPO / "rtf_engineering" / "rtf_v0_4_1" / "src"
NRTF_SRC = REPO / "experimental" / "nrtf-aww-cleanroom-v0_3_1" / "src"
sys.path.insert(0, str(RTF_SRC))
sys.path.insert(0, str(NRTF_SRC))

import rtf_v4.tokenizer as rtf_mod  # noqa: E402
import nrtf_v3.tokenizer as nrtf_mod  # noqa: E402
from rtf_v4.tokenizer import RTFTokenizerV4, UNK_ID as RTF_UNK, EOS_ID as RTF_EOS  # noqa: E402
from nrtf_v3.tokenizer import (  # noqa: E402
    AwwCleanroomTokenizerV3,
    AwwTokenizerConfigV3,
    CANONICAL_STATUS as NRTF_STATUS,
    UNK as NRTF_UNK,
    EOS as NRTF_EOS,
)

import tokenizers  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
from tokenizers.decoders import ByteLevel as ByteLevelDecoder  # noqa: E402
from tokenizers.models import BPE  # noqa: E402
from tokenizers.pre_tokenizers import ByteLevel as ByteLevelPreTokenizer  # noqa: E402
from tokenizers.trainers import BpeTrainer  # noqa: E402

SPECIALS_BPE = ["<pad>", "<unk>", "<bos>", "<eos>"]
BPE_PAD, BPE_UNK, BPE_BOS, BPE_EOS = 0, 1, 2, 3
WARMUP = 2
REPEATS = 10
CTX = 256

EXPECTED_DATASET_HASHES = {
    ("gsm8k_main", "train"): "a502e087d6b5daa6376cccfcc7fbf7039adfcc97766965a48ac47a7b019111bc",
    ("gsm8k_main", "test"): "99a71b6709c3d63bc573928078bb1b0cfcaff4caaa55f99dbf4d4c92110136f2",
    ("cpython_stdlib", "train"): "a7b34fdf5bb81c931b5917c7f1ab37098a6dac988b829b294c5493e16c0fa25b",
    ("cpython_stdlib", "test"): "b10567ecbc8557b9c89e2d8ac7b3da3abccbb548e5f5c666cd655bd98fbf9dd2",
    ("mbpp_sanitized", "train"): "84e23cea36eb76493716cfdc260c79485ddf21f6b16d321acea976f0ffa2801a",
    ("mbpp_sanitized", "test"): "9dc898911fd047f67d6767696d5d5455dec05610ad9200f60fefc330c56bf1f3",
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def hash_token_vecs_u64(vecs: list[list[int]]) -> str:
    """Matches Rust `hash_token_vecs_usize` (u64 len LE + u64 ids LE)."""
    h = hashlib.sha256()
    pack_u64 = struct.Struct("<Q").pack
    for v in vecs:
        h.update(pack_u64(len(v)))
        if v:
            h.update(struct.pack(f"<{len(v)}Q", *v))
    return h.hexdigest()


def hash_token_vecs_u32(vecs: list[list[int]]) -> str:
    """Matches Rust `hash_token_vecs_u32` (u64 len LE + u32 ids LE)."""
    h = hashlib.sha256()
    pack_u64 = struct.Struct("<Q").pack
    for v in vecs:
        h.update(pack_u64(len(v)))
        if v:
            h.update(struct.pack(f"<{len(v)}I", *v))
    return h.hexdigest()


def chunk_ids(ids: list[int], ctx: int = CTX) -> list[list[int]]:
    """Exact replica of run_phase6.py::chunk_ids."""
    return [ids[i : i + ctx] for i in range(0, max(1, len(ids) - 1), ctx) if len(ids[i : i + ctx]) >= 2]


def load_jsonl_texts(path: Path) -> list[str]:
    return [
        json.loads(line)["text"]
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


class Bpe2kArm:
    """Exact Phase 6 Bpe2kArm from benchmark_tokenizers.py (HF tokenizers 0.23.3)."""

    def __init__(self, vocab_size: int = 2048) -> None:
        self.target_vocab_size = vocab_size
        self.tok: Tokenizer | None = None
        self.vocab_size = 0

    def fit(self, texts: list[str]) -> None:
        tok = Tokenizer(BPE())
        tok.pre_tokenizer = ByteLevelPreTokenizer(add_prefix_space=False)
        tok.decoder = ByteLevelDecoder()
        trainer = BpeTrainer(
            vocab_size=self.target_vocab_size,
            special_tokens=SPECIALS_BPE,
            min_frequency=2,
            initial_alphabet=ByteLevelPreTokenizer.alphabet(),
            show_progress=False,
        )
        tok.train_from_iterator(texts, trainer=trainer)
        self.tok = tok
        self.vocab_size = tok.get_vocab_size()

    def encode(self, text: str) -> list[int]:
        assert self.tok is not None
        return [BPE_BOS] + self.tok.encode(text).ids + [BPE_EOS]

    def decode_bytes(self, ids: list[int]) -> bytes:
        assert self.tok is not None
        clean = [i for i in ids if i not in (BPE_PAD, BPE_UNK, BPE_BOS, BPE_EOS)]
        return self.tok.decode(clean, skip_special_tokens=False).encode("utf-8")


def analyze_rtf_anatomy(rtf: RTFTokenizerV4, encoded_docs: list[list[int]]) -> dict:
    """Compute exact RTF [T,R,V], whitespace, and fallback anatomy from token IDs."""
    id_kind = rtf._id_to_kind
    itos = rtf.itos
    r_byte = rtf._r_byte_id
    r_ws = rtf._r_ws_id
    t_tok = r_tok = v_tok = eos_tok = ws_pairs = fb_val = 0
    fb_by_role: Counter = Counter()
    for ids in encoded_docs:
        prev_r = -1
        for idx in ids:
            k = id_kind[idx]
            if k == 1:
                eos_tok += 1
                prev_r = -1
            elif k == 2:
                t_tok += 1
                prev_r = -1
            elif k == 3:
                r_tok += 1
                prev_r = idx
            elif k == 4:
                v_tok += 1
                if prev_r == r_ws:
                    ws_pairs += 2
                elif prev_r == r_byte:
                    fb_val += 1
                prev_r = -1
            else:
                prev_r = -1
    return {
        "t_tokens": t_tok,
        "r_tokens": r_tok,
        "v_tokens": v_tok,
        "eos_tokens": eos_tok,
        "ws_pair_tokens": ws_pairs,
        "fallback_value_tokens": fb_val,
        "fallback_pair_tokens": fb_val * 2,
        "note": "Role-level fallback attribution computed separately via original-atom fallback check where needed",
    }


def analyze_nrtf_anatomy(nrtf: AwwCleanroomTokenizerV3, test_docs: list[str], encoded_docs: list[list[int]]) -> dict:
    byte_id_set = set(nrtf._byte_ids)
    t2i = nrtf._token_to_id
    i2t = nrtf._id_to_token
    direct_hits = subchunk_hits = fb_tok = ws_hits = eos_tok = 0
    fb_by_class: Counter = Counter()
    for d, ids in zip(test_docs, encoded_docs):
        for idx in ids:
            if idx == NRTF_EOS:
                eos_tok += 1
            elif idx in byte_id_set:
                fb_tok += 1
            else:
                tok = i2t[idx]
                if tok and tok.isspace():
                    ws_hits += 1
    # Direct vs subchunk count by walking spans (read-only)
    span_re = nrtf_mod._SPAN_RE
    esc_fn = nrtf._escape_if_needed
    sub_re = nrtf_mod._SUBCHUNK_RE
    for d in test_docs:
        for s in span_re.findall(d):
            sp = esc_fn(s) if (s and s[0] == "<") else s
            if sp in t2i:
                direct_hits += 1
            else:
                is_esc = sp[0] == "<" and sp.startswith(nrtf_mod._ESCAPE_PREFIX)
                raw_sp = sp[len(nrtf_mod._ESCAPE_PREFIX) :] if is_esc else sp
                if nrtf.config.subword_fallback and not is_esc and len(raw_sp) > 3 and not raw_sp.isspace():
                    chunks = sub_re.findall(raw_sp)
                    if len(chunks) > 1 and "".join(chunks) == raw_sp:
                        for ch in chunks:
                            c_sp = esc_fn(ch) if ch[0] == "<" else ch
                            if c_sp in t2i:
                                subchunk_hits += 1
                            else:
                                cls = (
                                    "digits" if ch.isdigit()
                                    else "identifier_or_word" if all(ord(c) < 128 and (c.isalnum() or c == "_") for c in ch)
                                    else "non_ascii" if any(ord(c) >= 128 for c in ch)
                                    else "symbol_or_punct"
                                )
                                fb_by_class[cls] += len(ch.encode("utf-8"))
                        continue
                cls = (
                    "digits" if raw_sp.isdigit()
                    else "identifier_or_word" if all(ord(c) < 128 and (c.isalnum() or c == "_") for c in raw_sp)
                    else "non_ascii" if any(ord(c) >= 128 for c in raw_sp)
                    else "symbol_or_punct"
                )
                fb_by_class[cls] += len(raw_sp.encode("utf-8"))
    return {
        "direct_span_hits": direct_hits,
        "ws_span_hits": ws_hits,
        "subchunk_hits": subchunk_hits,
        "byte_fallback_tokens": fb_tok,
        "eos_tokens": eos_tok,
        "fallback_by_class": dict(fb_by_class),
    }


def run_edge_case_probes(rtf: RTFTokenizerV4, nrtf: AwwCleanroomTokenizerV3, bpe: Bpe2kArm) -> dict:
    cases = {
        "empty_string": "",
        "whitespace_variants": " \t\r\n\n    \f\v        ",
        "unicode_multibyte": "héllo 世界 🚀 π≈3.14159 — naïve café",
        "special_tokens_literal": "<pad> <unk> <bos> <eos> <0x41> <0xff> <esc>:<pad>",
        "unseen_ascii_ident": "zzqx_unseen_98765_FooBarBaz",
    }
    res = {}
    for name, text in cases.items():
        r_ids = rtf.encode_text(text)
        r_dec = rtf.decode_bytes(r_ids, stop_at_eos=True, strict=True)
        n_ids = nrtf.encode(text, add_eos=True)
        n_dec = nrtf.decode_bytes(n_ids, skip_special=True, stop_at_eos=True, on_unk="strict")
        b_ids = bpe.encode(text)
        b_dec = bpe.decode_bytes(b_ids)
        orig = text.encode("utf-8")
        res[name] = {
            "RTF_0_4_1_PYTHON": {"exact_bytes": r_dec == orig, "len_tokens": len(r_ids)},
            "NRTF_0_3_1_PYTHON": {"exact_bytes": n_dec == orig, "len_tokens": len(n_ids)},
            "BPE_2K_PYTHON": {"exact_bytes": b_dec == orig, "len_tokens": len(b_ids)},
        }
    # Raw arbitrary bytes incl NUL and invalid UTF-8
    raw = b"\x00\x01hello\xff\xfe\x80world\x00"
    r_b_ids = rtf.encode_bytes(raw)
    r_b_dec = rtf.decode_bytes(r_b_ids, stop_at_eos=True, strict=True)
    n_b_ids = nrtf.encode_bytes(raw, add_eos=True)
    n_b_dec = nrtf.decode_bytes(n_b_ids, skip_special=True, stop_at_eos=True, on_unk="strict")
    res["raw_invalid_utf8_bytes"] = {
        "RTF_0_4_1_PYTHON": {"exact_bytes": r_b_dec == raw, "len_tokens": len(r_b_ids)},
        "NRTF_0_3_1_PYTHON": {"exact_bytes": n_b_dec == raw, "len_tokens": len(n_b_ids)},
        "BPE_2K_PYTHON": {"supported": False, "note": "HF Bpe2kArm accepts str input only (UTF-8 text)"},
    }
    return res


def stats_block(times: list[float], rates: list[float]) -> dict:
    return {
        "mean_s": statistics.mean(times),
        "sd_s": statistics.stdev(times),
        "min_s": min(times),
        "max_s": max(times),
        "mean_mb_s_decimal": statistics.mean(rates),
        "sd_mb_s_decimal": statistics.stdev(rates),
        "min_mb_s_decimal": min(rates),
        "max_mb_s_decimal": max(rates),
        "median_mb_s_decimal": statistics.median(rates),
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gc_initial = {
        "enabled": gc.isenabled(),
        "thresholds": list(gc.get_threshold()),
        "initial_counts": list(gc.get_count()),
        "initial_stats": gc.get_stats(),
    }

    # Verify dataset SHA-256 hashes before anything runs
    datasets = [
        ("gsm8k_main", "gsm8k"),
        ("cpython_stdlib", "cpython_stdlib"),
        ("mbpp_sanitized", "mbpp"),
    ]
    dataset_manifest = {}
    for ds_name, ds_sub in datasets:
        for split in ("train", "test"):
            p = DS_ROOT / ds_sub / f"{split}.jsonl"
            h = sha256_file(p)
            exp = EXPECTED_DATASET_HASHES[(ds_name, split)]
            if h != exp:
                raise RuntimeError(f"DATASET SHA256 MISMATCH for {ds_name}/{split}: {h} != {exp}")
            dataset_manifest[f"{ds_name}/{split}"] = {"path": str(p), "sha256": h, "bytes": p.stat().st_size}

    # Load Rust frozen reference summary
    rust_summary_list = json.loads((RUST_REF / "benchmark_summary.json").read_text(encoding="utf-8"))
    rust_lookup = {(r["dataset"], r["tokenizer"]): r for r in rust_summary_list}
    rust_anat_list = json.loads((RUST_REF / "anatomy_metadata.json").read_text(encoding="utf-8"))
    rust_anat = {(r["dataset"], r["tokenizer"]): r for r in rust_anat_list}

    summary_rows = []
    eff_rows = []
    raw_rows = []
    recon_rows = []
    parity_rows = []
    cmp_rows = []
    diag_strict_false_rows = []
    anatomy_list = []
    edge_cases_by_ds = {}
    gc_run_stats = {}

    print(f"Python: {sys.version}")
    print(f"tokenizers: {tokenizers.__version__} | GC enabled={gc.isenabled()} thresholds={gc.get_threshold()}")
    print("=== Running RTF_NRTF_PYTHON_BPE_BENCHMARK_001 (warmup=2, repeats=10, decimal MB/s) ===\n")

    for ds_name, ds_sub in datasets:
        train_docs = load_jsonl_texts(DS_ROOT / ds_sub / "train.jsonl")
        test_docs = load_jsonl_texts(DS_ROOT / ds_sub / "test.jsonl")
        orig_bytes_list = [d.encode("utf-8") for d in test_docs]
        orig_sha_list = [sha256_bytes(b) for b in orig_bytes_list]
        total_bytes = sum(len(b) for b in orig_bytes_list)
        total_chars = sum(len(d) for d in test_docs)
        mb_dec = total_bytes / 1_000_000.0

        # Instantiate and fit all 3 arms
        t0 = time.perf_counter()
        rtf = RTFTokenizerV4()
        rtf.fit_texts(train_docs)
        rtf_fit_s = time.perf_counter() - t0

        t0 = time.perf_counter()
        nrtf = AwwCleanroomTokenizerV3(AwwTokenizerConfigV3())
        nrtf.fit(train_docs)
        nrtf_fit_s = time.perf_counter() - t0

        t0 = time.perf_counter()
        bpe = Bpe2kArm(vocab_size=2048)
        bpe.fit(train_docs)
        bpe_fit_s = time.perf_counter() - t0

        # Edge-case probes on CPython model (representative largest vocab) + record per dataset
        edge_cases_by_ds[ds_name] = run_edge_case_probes(rtf, nrtf, bpe)

        arms = [
            (
                "RTF_0_4_1_PYTHON",
                "RTF_0_4_1_RUST",
                "RTF_V0_4_1_PYTHON (canonical remains RTF 0.2.1)",
                rtf_fit_s,
                rtf.vocab_size,
                RTF_UNK,
                lambda d, r=rtf: r.encode_text(d),
                lambda ids, r=rtf: r.decode_bytes(ids, stop_at_eos=True, strict=True),
                hash_token_vecs_u64,
                "V:B_xx byte-value atoms only; each unseen byte emits 2 tokens (R:UTF8_BYTE + V:B_xx)",
            ),
            (
                "NRTF_0_3_1_PYTHON",
                "NRTF_0_3_1_RUST",
                f"{NRTF_STATUS} (non-canonical; G14 PARTIAL)",
                nrtf_fit_s,
                nrtf.vocab_size,
                NRTF_UNK,
                lambda d, n=nrtf: n.encode(d, add_eos=True),
                lambda ids, n=nrtf: n.decode_bytes(ids, skip_special=True, stop_at_eos=True, on_unk="strict"),
                hash_token_vecs_u64,
                "Single <0xXX> byte token per unseen byte (1 token per fallback byte)",
            ),
            (
                "BPE_2K_PYTHON",
                "BPE_2K_RUST",
                "REFERENCE_BPE_2048 (HF tokenizers 0.23.3 Python bindings over Rust core)",
                bpe_fit_s,
                bpe.vocab_size,
                BPE_UNK,
                lambda d, b=bpe: b.encode(d),
                lambda ids, b=bpe: b.decode_bytes(ids),
                hash_token_vecs_u32,
                "No separate fallback mechanism; full 256-byte ByteLevel initial alphabet guarantees 0 OOV",
            ),
        ]

        for py_name, rs_name, gov_status, fit_s, v_size, unk_id, enc_fn, dec_fn, hash_fn, fb_sem in arms:
            # 1. Verification pass (encoding + exact byte SHA-256 reconstruction)
            encoded = [enc_fn(d) for d in test_docs]
            ref_hash = hash_fn(encoded)
            used_ids = set()
            unk_cnt = 0
            tot_tok = 0
            hits = 0
            for idx, (ids, ob, oh) in enumerate(zip(encoded, orig_bytes_list, orig_sha_list)):
                tot_tok += len(ids)
                for tid in ids:
                    used_ids.add(tid)
                    if tid == unk_id:
                        unk_cnt += 1
                dec = dec_fn(ids)
                dh = sha256_bytes(dec)
                eq = (dec == ob) and (dh == oh)
                if eq:
                    hits += 1
                recon_rows.append({
                    "dataset": ds_name,
                    "tokenizer": py_name,
                    "doc_idx": idx,
                    "orig_bytes": len(ob),
                    "dec_bytes": len(dec),
                    "exact_equal": str(eq).lower(),
                    "orig_sha256": oh,
                    "dec_sha256": dh,
                })

            # 2. Anatomy metadata & fallback stats
            if py_name == "RTF_0_4_1_PYTHON":
                anat = analyze_rtf_anatomy(rtf, encoded)
                anat.update({"dataset": ds_name, "tokenizer": py_name})
                anatomy_list.append(anat)
                fb_cnt = anat["fallback_value_tokens"]
                eff_fb_cnt = anat["fallback_pair_tokens"]
                struct_cnt = anat["t_tokens"] + anat["r_tokens"] + anat["eos_tokens"]
                ws_cnt = anat["ws_pair_tokens"]
                sem_note = "Structured [T,R,V] stream; structural = T:+R:+EOS; ws = WHITESPACE (R,V) pairs; fallback = 2x pair"
            elif py_name == "NRTF_0_3_1_PYTHON":
                anat = analyze_nrtf_anatomy(nrtf, test_docs, encoded)
                anat.update({"dataset": ds_name, "tokenizer": py_name})
                anatomy_list.append(anat)
                fb_cnt = anat["byte_fallback_tokens"]
                eff_fb_cnt = fb_cnt
                struct_cnt = anat["eos_tokens"]
                ws_cnt = anat["ws_span_hits"]
                sem_note = "Flat span stream; special = EOS only; ws = whitespace span hits; fallback = 1x <0xXX>"
            else:
                fb_cnt = 0
                eff_fb_cnt = 0
                struct_cnt = len(test_docs) * 2
                ws_cnt = 0
                sem_note = "ByteLevel BPE stream (Rust core via PyO3); special = BOS+EOS (2/doc); whitespace merged in BPE"

            # 3. Timed encode (warmup=2, repeats=10, GC left default enabled)
            for _ in range(WARMUP):
                _ = [enc_fn(d) for d in test_docs]
            gc_before = gc.get_stats()
            enc_times, enc_rates = [], []
            det_ok = True
            for r in range(REPEATS):
                t0 = time.perf_counter()
                out = [enc_fn(d) for d in test_docs]
                dt = time.perf_counter() - t0
                rate = mb_dec / dt
                det = (hash_fn(out) == ref_hash)
                if not det:
                    det_ok = False
                enc_times.append(dt)
                enc_rates.append(rate)
                raw_rows.append({
                    "dataset": ds_name,
                    "tokenizer": py_name,
                    "operation": "encode",
                    "repeat_idx": r,
                    "utf8_bytes": total_bytes,
                    "elapsed_s": f"{dt:.9f}",
                    "rate_mb_s_decimal": f"{rate:.6f}",
                    "determinism_match_ref": str(det).lower(),
                })
            gc_after_enc = gc.get_stats()

            # 4. Timed decode (warmup=2, repeats=10)
            for _ in range(WARMUP):
                _ = [dec_fn(ids) for ids in encoded]
            dec_times, dec_rates = [], []
            for r in range(REPEATS):
                t0 = time.perf_counter()
                out_d = [dec_fn(ids) for ids in encoded]
                dt = time.perf_counter() - t0
                rate = mb_dec / dt
                det = all(dec == ob for dec, ob in zip(out_d, orig_bytes_list))
                if not det:
                    det_ok = False
                dec_times.append(dt)
                dec_rates.append(rate)
                raw_rows.append({
                    "dataset": ds_name,
                    "tokenizer": py_name,
                    "operation": "decode",
                    "repeat_idx": r,
                    "utf8_bytes": total_bytes,
                    "elapsed_s": f"{dt:.9f}",
                    "rate_mb_s_decimal": f"{rate:.6f}",
                    "determinism_match_ref": str(det).lower(),
                })
            gc_after_dec = gc.get_stats()

            gc_run_stats[f"{ds_name}/{py_name}"] = {
                "enc_collections_delta": [a["collections"] - b["collections"] for a, b in zip(gc_after_enc, gc_before)],
                "dec_collections_delta": [a["collections"] - b["collections"] for a, b in zip(gc_after_dec, gc_after_enc)],
            }

            es = stats_block(enc_times, enc_rates)
            ds_st = stats_block(dec_times, dec_rates)

            # Separate diagnostic: RTF strict=False decode (NOT mixed into primary!)
            if py_name == "RTF_0_4_1_PYTHON":
                for _ in range(WARMUP):
                    _ = [rtf.decode_bytes(ids, stop_at_eos=True, strict=False) for ids in encoded]
                sf_t, sf_r = [], []
                for r in range(REPEATS):
                    t0 = time.perf_counter()
                    out_sf = [rtf.decode_bytes(ids, stop_at_eos=True, strict=False) for ids in encoded]
                    dt = time.perf_counter() - t0
                    sf_t.append(dt)
                    sf_r.append(mb_dec / dt)
                sfs = stats_block(sf_t, sf_r)
                diag_strict_false_rows.append({
                    "dataset": ds_name,
                    "tokenizer": "RTF_0_4_1_PYTHON_STRICT_FALSE_DIAG",
                    "docs": len(test_docs),
                    "utf8_bytes": total_bytes,
                    "dec_mean_s": f"{sfs['mean_s']:.9f}",
                    "dec_sd_s": f"{sfs['sd_s']:.9f}",
                    "dec_mean_mb_s_decimal": f"{sfs['mean_mb_s_decimal']:.4f}",
                    "dec_sd_mb_s_decimal": f"{sfs['sd_mb_s_decimal']:.4f}",
                    "dec_min_mb_s_decimal": f"{sfs['min_mb_s_decimal']:.4f}",
                    "dec_max_mb_s_decimal": f"{sfs['max_mb_s_decimal']:.4f}",
                    "strict_true_mean_mb_s_decimal": f"{ds_st['mean_mb_s_decimal']:.4f}",
                    "speedup_strict_false_over_true": f"{sfs['mean_mb_s_decimal'] / ds_st['mean_mb_s_decimal']:.4f}",
                })

            # 5. Parity verification vs frozen Rust & Phase 6
            rs = rust_lookup[(ds_name, rs_name)]
            exact_sha_match = (ref_hash == rs["ref_encoded_sha256"])
            p6_chunk_mism = None
            p6_n_chunks = None
            if py_name == "BPE_2K_PYTHON":
                pkl_path = P6_CACHE / f"{ds_name}__BPE_2K" / "encoded_splits.pkl"
                if pkl_path.exists():
                    with pkl_path.open("rb") as f:
                        cached = pickle.load(f)
                    exp_chunks = cached["test"]["seqs"]
                    act_chunks = []
                    for seq in encoded:
                        act_chunks.extend(chunk_ids(seq, CTX))
                    p6_n_chunks = len(exp_chunks)
                    p6_chunk_mism = sum(
                        1 for i in range(max(len(exp_chunks), len(act_chunks)))
                        if (exp_chunks[i] if i < len(exp_chunks) else None)
                        != (act_chunks[i] if i < len(act_chunks) else None)
                    )

            parity_rows.append({
                "dataset": ds_name,
                "py_tokenizer": py_name,
                "rs_tokenizer": rs_name,
                "py_vocab_size": v_size,
                "rs_vocab_size": rs["vocab_size"],
                "vocab_match": str(v_size == rs["vocab_size"]).lower(),
                "py_total_tokens": tot_tok,
                "rs_total_tokens": rs["total_tokens"],
                "token_count_match": str(tot_tok == rs["total_tokens"]).lower(),
                "py_fallback_count": fb_cnt,
                "rs_fallback_count": rs["fallback_count"],
                "fallback_count_match": str(fb_cnt == rs["fallback_count"]).lower(),
                "py_ref_encoded_sha256": ref_hash,
                "rs_ref_encoded_sha256": rs["ref_encoded_sha256"],
                "exact_token_id_sha256_match": str(exact_sha_match).lower(),
                "phase6_test_chunks": "" if p6_n_chunks is None else p6_n_chunks,
                "phase6_chunk_mismatches": "" if p6_chunk_mism is None else p6_chunk_mism,
                "exact_byte_reconstruction_match": f"{hits}/{len(test_docs)}",
            })

            srow = {
                "dataset": ds_name,
                "tokenizer": py_name,
                "governance_status": gov_status,
                "docs": len(test_docs),
                "utf8_bytes": total_bytes,
                "utf8_chars": total_chars,
                "total_tokens": tot_tok,
                "tokens_per_byte": tot_tok / total_bytes,
                "bytes_per_token": total_bytes / tot_tok,
                "tokens_per_char": tot_tok / total_chars,
                "vocab_size": v_size,
                "used_vocab_ids": len(used_ids),
                "vocab_utilization_pct": 100.0 * len(used_ids) / v_size,
                "oov_unk_count": unk_cnt,
                "fallback_count": fb_cnt,
                "fallback_pct": 100.0 * fb_cnt / tot_tok,
                "effective_pair_fallback_count": eff_fb_cnt,
                "effective_pair_fallback_pct": 100.0 * eff_fb_cnt / tot_tok,
                "fit_seconds": fit_s,
                "warmup": WARMUP,
                "repeats": REPEATS,
                **{f"enc_{k}": v for k, v in es.items()},
                **{f"dec_{k}": v for k, v in ds_st.items()},
                "exact_byte_matches": hits,
                "exact_byte_pct": 100.0 * hits / len(test_docs),
                "determinism_all_repeats_exact": det_ok,
                "ref_encoded_sha256": ref_hash,
                "fallback_semantics": fb_sem,
            }
            summary_rows.append(srow)

            eff_rows.append({
                "dataset": ds_name,
                "tokenizer": py_name,
                "docs": len(test_docs),
                "utf8_bytes": total_bytes,
                "utf8_chars": total_chars,
                "total_tokens": tot_tok,
                "tokens_per_byte": f"{tot_tok / total_bytes:.6f}",
                "bytes_per_token": f"{total_bytes / tot_tok:.6f}",
                "tokens_per_char": f"{tot_tok / total_chars:.6f}",
                "vocab_size": v_size,
                "used_vocab_ids": len(used_ids),
                "vocab_utilization_pct": f"{100.0 * len(used_ids) / v_size:.4f}",
                "oov_unk_count": unk_cnt,
                "fallback_count": fb_cnt,
                "fallback_pct": f"{100.0 * fb_cnt / tot_tok:.4f}",
                "effective_pair_fallback_count": eff_fb_cnt,
                "effective_pair_fallback_pct": f"{100.0 * eff_fb_cnt / tot_tok:.4f}",
                "structural_or_special_tokens": struct_cnt,
                "structural_or_special_pct": f"{100.0 * struct_cnt / tot_tok:.4f}",
                "ws_tokens": ws_cnt,
                "ws_pct": f"{100.0 * ws_cnt / tot_tok:.4f}",
                "semantics_note": sem_note,
            })

            cmp_rows.append({
                "dataset": ds_name,
                "family": py_name.replace("_PYTHON", ""),
                "py_tokenizer": py_name,
                "rs_tokenizer": rs_name,
                "py_fit_s": f"{fit_s:.6f}",
                "rs_fit_s": f"{rs['fit_seconds']:.6f}",
                "rust_fit_speedup": f"{fit_s / rs['fit_seconds']:.4f}",
                "py_enc_mb_s": f"{es['mean_mb_s_decimal']:.4f}",
                "py_enc_sd_mb_s": f"{es['sd_mb_s_decimal']:.4f}",
                "rs_enc_mb_s": f"{rs['enc_mean_mb_s_decimal']:.4f}",
                "rs_enc_sd_mb_s": f"{rs['enc_sd_mb_s_decimal']:.4f}",
                "rust_enc_speedup_over_py": f"{rs['enc_mean_mb_s_decimal'] / es['mean_mb_s_decimal']:.4f}",
                "py_dec_mb_s": f"{ds_st['mean_mb_s_decimal']:.4f}",
                "py_dec_sd_mb_s": f"{ds_st['sd_mb_s_decimal']:.4f}",
                "rs_dec_mb_s": f"{rs['dec_mean_mb_s_decimal']:.4f}",
                "rs_dec_sd_mb_s": f"{rs['dec_sd_mb_s_decimal']:.4f}",
                "rust_dec_speedup_over_py": f"{rs['dec_mean_mb_s_decimal'] / ds_st['mean_mb_s_decimal']:.4f}",
                "py_tokens": tot_tok,
                "rs_tokens": rs["total_tokens"],
                "token_count_diff_py_minus_rs": tot_tok - rs["total_tokens"],
                "token_id_sha256_match": str(exact_sha_match).lower(),
                "py_vocab_size": v_size,
                "rs_vocab_size": rs["vocab_size"],
                "comparison_type": (
                    "Pure Python vs Pure Rust"
                    if "BPE_2K" not in py_name
                    else "Rust core (PyO3 Python bindings) vs Rust crate (NOT pure Python)"
                ),
            })

            print(
                f"[{ds_name:14}] {py_name:18} | V={v_size:5} (rs={rs['vocab_size']:5}) | "
                f"tok={tot_tok:7} ({tot_tok/total_bytes:.4f} tok/B) | id_sha={str(exact_sha_match):5} | "
                f"enc={es['mean_mb_s_decimal']:6.2f}±{es['sd_mb_s_decimal']:4.2f} (rs={rs['enc_mean_mb_s_decimal']:5.2f}, {rs['enc_mean_mb_s_decimal']/es['mean_mb_s_decimal']:5.2f}x) | "
                f"dec={ds_st['mean_mb_s_decimal']:6.2f}±{ds_st['sd_mb_s_decimal']:4.2f} (rs={rs['dec_mean_mb_s_decimal']:6.2f}, {rs['dec_mean_mb_s_decimal']/ds_st['mean_mb_s_decimal']:5.2f}x) | "
                f"exact={hits}/{len(test_docs)} det={det_ok}"
            )

    # Save CSVs and JSONs
    def write_csv(name: str, rows: list[dict]) -> None:
        if not rows:
            return
        with (OUT_DIR / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    write_csv("benchmark_summary.csv", summary_rows)
    (OUT_DIR / "benchmark_summary.json").write_text(json.dumps(summary_rows, indent=2), encoding="utf-8")
    write_csv("raw_repeat_timings.csv", raw_rows)
    write_csv("token_efficiency_comparison.csv", eff_rows)
    write_csv("python_vs_rust_comparison.csv", cmp_rows)
    write_csv("reconstruction_verification.csv", recon_rows)
    write_csv("token_id_parity_verification.csv", parity_rows)
    write_csv("diagnostic_rtf_strict_false.csv", diag_strict_false_rows)
    (OUT_DIR / "anatomy_metadata.json").write_text(json.dumps(anatomy_list, indent=2), encoding="utf-8")
    (OUT_DIR / "edge_case_verification.json").write_text(json.dumps(edge_cases_by_ds, indent=2), encoding="utf-8")
    (OUT_DIR / "runtime_metadata.json").write_text(
        json.dumps(
            {
                "python_executable": sys.executable,
                "python_version": sys.version,
                "platform": platform.platform(),
                "tokenizers_version": importlib.metadata.version("tokenizers"),
                "gc_initial": gc_initial,
                "gc_run_stats": gc_run_stats,
                "datasets": dataset_manifest,
                "source_files": {
                    "rtf_v0_4_1_py": str(RTF_SRC / "rtf_v4" / "tokenizer.py"),
                    "rtf_v0_4_1_py_sha256": sha256_file(RTF_SRC / "rtf_v4" / "tokenizer.py"),
                    "nrtf_v0_3_1_py": str(NRTF_SRC / "nrtf_v3" / "tokenizer.py"),
                    "nrtf_v0_3_1_py_sha256": sha256_file(NRTF_SRC / "nrtf_v3" / "tokenizer.py"),
                    "p6_benchmark_tokenizers_py": str(WS / "TBAF_PHASE6_CONFIRMATORY_VALIDATION_001" / "scripts" / "benchmark_tokenizers.py"),
                    "p6_benchmark_tokenizers_py_sha256": sha256_file(WS / "TBAF_PHASE6_CONFIRMATORY_VALIDATION_001" / "scripts" / "benchmark_tokenizers.py"),
                },
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"\n=== PYTHON BENCHMARK COMPLETE — Outputs written to {OUT_DIR} ===")


if __name__ == "__main__":
    main()
