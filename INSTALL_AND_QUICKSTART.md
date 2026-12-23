# Installation & Quickstart Guide (`RTF-NRTF-Tokenizer`)

All Python packages in this repository are pure Python (`>= 3.10`) with zero required external runtime dependencies.

> [!NOTE]
> **Python 3.12+ Fresh `venv` Tip:** Fresh Python 3.12+ virtual environments bundle `pip` without `setuptools`. Use standard `pip install --no-deps <path>` (PEP 517 build isolation fetches/caches `setuptools>=68`), or run `pip install setuptools` first if installing offline with `--no-build-isolation`.

---

## 1. Primary Installation — Approved Canonical Release (`RTF 0.2.1`)

Use this command unless you explicitly need an unpromoted engineering patch or a non-canonical research prototype:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Linux/macOS: source .venv/bin/activate
pip install --no-deps ./rtf_published/relational-token-framework
```

Quick verification:

```python
from rtf import RTF, RTFTokenizer

tok = RTFTokenizer(kind="atoms").fit_texts(
    ["def add(a, b): return a + b", "The cat sat.", "10 + 32 = 42"],
    ["python", "english", "math"],
)
ids = tok.encode_text("a = 2 + 3", "python")
print(tok.decode_atoms(ids))
```

> **Note:** The frozen package's internal `rtf_published/relational-token-framework/README.md` retains its original `0.2.0` heading unmodified for provenance; `pyproject.toml` declares `version = "0.2.1"`. See [`rtf_published/relational-token-framework/README.md`](rtf_published/relational-token-framework/README.md) for the original full API guide and [`examples/`](rtf_published/relational-token-framework/examples/) for examples.

---

## 2. Engineering Versions *(Non-Canonical — Not Promoted)*

> [!WARNING]
> The packages below (`rtf_v3`, `rtf_v4`) are **engineering/patch lines** from Phases 7–8. They are **not** formally promoted to replace canonical `RTF 0.2.1`. Each uses its own import namespace so it can be installed alongside `rtf` without symbol collisions.

```powershell
# Phase 7 engineering version (rtf_v3, 0.3.0)
pip install --no-deps ./rtf_engineering/rtf_v0_3_0

# Phase 8 engineering version (rtf_v4, 0.4.0) or bounded patch (0.4.1)
pip install --no-deps ./rtf_engineering/rtf_v0_4_1   # patched 0.4.1 (or ./rtf_engineering/rtf_v0_4_0)
```

### Usage Example — RTF `v0.4.0` / `v0.4.1` (`relational-token-framework-v4`, engineering API)

```python
import tempfile
from pathlib import Path
import rtf_v4
from rtf_v4 import RTFTokenizerV4

corpus = [
    "def add(a, b):\n    return a + b\n",
    "x = 42  # total\n",
    "Unicode: pi=3.14 -- cafe\t\r\n",
]
sample = "def mul(x, y):\n    # cafe\x00test\n    return x * y\n"
sample_bytes = sample.encode("utf-8")

tok = RTFTokenizerV4(
    kind="atoms_v4",
    min_freq=1,
    byte_fallback=True,
    preserve_whitespace=True,
    split_subwords="fallback",
).fit_texts(corpus)

# Text & raw-byte encoding
ids = tok.encode_text(sample)
assert tok.decode_bytes(ids, strict=True) == sample_bytes
assert tok.decode_source(ids, strict=True) == sample

# Raw bytes containing invalid UTF-8 sequences
raw_bin = b"\xff\xfe\x00hello\r\n"
bin_ids = tok.encode_bytes(raw_bin)
assert tok.decode_bytes(bin_ids, strict=True) == raw_bin

# Self-check invariants (returns list of {"code": ..., "status": "PASS"|"FAIL"})
assert all(item["status"] == "PASS" for item in tok.validate())

# SHA-256 verified persistence
with tempfile.TemporaryDirectory() as td:
    snap = Path(td) / "rtf_v4.json"
    tok.save(snap)
    loaded = RTFTokenizerV4.load(snap)
    assert loaded.decode_bytes(loaded.encode_bytes(sample_bytes), strict=True) == sample_bytes
print("RTF", rtf_v4.__version__, "verified OK")
```

### Usage Example — RTF `v0.3.0` (`relational-token-framework-v3`, Phase 7 engineering version)

```python
from rtf_v3 import RTFTokenizerV3

tok3 = RTFTokenizerV3(
    kind="atoms_v3", min_freq=1, byte_fallback=True,
    preserve_whitespace=True, split_subwords=True,
).fit_texts(["def f():\n    return 1\n"])
ids3 = tok3.encode_text("def g():\n    return 2\n")
assert tok3.decode_source(ids3) == "def g():\n    return 2\n"
```

---

## 3. Experimental NRTF Prototypes *(Strictly Non-Canonical)*

> [!CAUTION]
> All NRTF packages are **`NON_CANONICAL_INTERNAL_PROTOTYPE_*`** (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`). Canonical NRTF/AWW identity, rights, and acceptance gates remain unresolved. Do **not** present NRTF as a released or production tokenizer.

```powershell
# Phase 7 non-canonical prototype (nrtf_v2, 0.2.0*)
pip install --no-deps ./experimental/nrtf-aww-cleanroom-v0_2_0

# Phase 8 non-canonical prototype (nrtf_v3, 0.3.0*) or bounded patch (0.3.1*)
pip install --no-deps ./experimental/nrtf-aww-cleanroom-v0_3_1   # patched 0.3.1* (or ./experimental/nrtf-aww-cleanroom-v0_3_0)
```

### Usage Example — NRTF `v0.3.0*` / `v0.3.1*` (`nrtf-aww-cleanroom-v3` — Non-Canonical Prototype)

> [!CAUTION]
> Always set `max_vocab_size >= 259` (`3` special tokens `[BOS]`, `[EOS]`, `<unk>` plus `256` byte tokens `<0x00>..<0xff>`). Lower values raise `TokenizerError`.

```python
import tempfile
from pathlib import Path
import nrtf_v3
from nrtf_v3 import AwwCleanroomTokenizerV3, AwwTokenizerConfigV3, CANONICAL_STATUS

assert CANONICAL_STATUS in ("NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_0", "NON_CANONICAL_INTERNAL_PROTOTYPE_0_3_1")

corpus = ["def add(a, b):\n    return a + b\n", "x = 42  # total\n"]
sample = "def mul(x, y):\n    # cafe\x00test\n    return x * y\n"
sample_bytes = sample.encode("utf-8")

tok_n3 = AwwCleanroomTokenizerV3(
    AwwTokenizerConfigV3(min_freq=1, max_vocab_size=512)
).fit(corpus)

ids = tok_n3.encode(sample)
assert tok_n3.decode_bytes(ids) == sample_bytes
assert tok_n3.decode(ids) == sample
assert all(item["status"] == "PASS" for item in tok_n3.validate())

with tempfile.TemporaryDirectory() as td:
    snap = Path(td) / "nrtf_v3.json"
    tok_n3.save(snap)
    loaded = AwwCleanroomTokenizerV3.load(snap)
    assert loaded.decode_bytes(loaded.encode_bytes(sample_bytes)) == sample_bytes
print("NRTF", nrtf_v3.__version__, CANONICAL_STATUS, "verified OK")
```

### Usage Example — NRTF `v0.2.0*` (`nrtf-aww-cleanroom-v2` — Phase 7 Non-Canonical Prototype)

```python
from nrtf_v2 import AwwCleanroomTokenizerV2, AwwTokenizerConfigV2

tok_n2 = AwwCleanroomTokenizerV2(
    AwwTokenizerConfigV2(min_freq=1, max_vocab_size=512)
).fit(["def add(a, b):\n    return a + b\n"])
ids_n2 = tok_n2.encode("def add(a, b):\n    return a + b\n")
assert tok_n2.decode(ids_n2) == "def add(a, b):\n    return a + b\n"
```

---

## 4. Running Unit Tests

```powershell
pip install pytest

# Canonical baseline (RTF 0.2.1)
pytest rtf_published/relational-token-framework/tests -q

# Engineering patch lines (non-canonical)
pytest rtf_engineering/rtf_v0_3_0/tests -q             # 5 passed (historical)
pytest rtf_engineering/rtf_v0_4_0/tests -q             # 5 passed (historical)
pytest rtf_engineering/rtf_v0_4_1/tests -q             # 6 passed (historical)

# Experimental NRTF prototypes (non-canonical)
pytest experimental/nrtf-aww-cleanroom-v0_2_0/tests -q # 5 passed (historical)
pytest experimental/nrtf-aww-cleanroom-v0_3_0/tests -q # 4 passed (historical)
pytest experimental/nrtf-aww-cleanroom-v0_3_1/tests -q # 7 passed (historical)
```

*(Historical pass counts recorded prior to this documentation update; no tests were executed as part of repository organization.)*

## 5. Rust Crates (`rust/`)

- `rust/rtf_v4_rs/` (`0.4.1`, engineering Rust port — not promoted)
- `rust/nrtf_v3_rs/` (`0.3.1*`, non-canonical Rust prototype)

To build the benchmarking harnesses against these crates without duplicating tokenizer source, see `rust_harnesses/CROSS_REPO_BUILD.md` in [`Done-2005/TBAF-Benchmarking`](https://github.com/Done-2005/TBAF-Benchmarking).
