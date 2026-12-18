# Installation & Quickstart Guide (`RTF-NRTF-Tokenizer`)

All Phase 7 and Phase 8 packages are pure Python (`>= 3.10`) with zero external runtime dependencies.

> [!NOTE]
> **Python 3.12+ Fresh `venv` Tip:** Fresh Python 3.12+ virtual environments bundle `pip` without `setuptools`. Use standard `pip install --no-deps <path>` (PEP 517 build isolation fetches/caches `setuptools>=68`), or run `pip install setuptools` first if installing offline with `--no-build-isolation`.

---

## 1. Tested Package Installation Commands

From the root of a local clone of `Done-2005/RTF-NRTF-Tokenizer`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Linux/macOS: source .venv/bin/activate

# Track A — Canonical baseline (0.2.1) and Engineering versions (0.3.0, 0.4.0, 0.4.1 patch)
pip install --no-deps ./rtf_published/relational-token-framework
pip install --no-deps ./rtf_engineering/rtf_v0_3_0
pip install --no-deps ./rtf_engineering/rtf_v0_4_1   # patched 0.4.1 (or ./rtf_engineering/rtf_v0_4_0)

# Track B — Non-canonical clean-room prototypes (0.2.0*, 0.3.0*, 0.3.1* patch)
pip install --no-deps ./experimental/nrtf-aww-cleanroom-v0_2_0
pip install --no-deps ./experimental/nrtf-aww-cleanroom-v0_3_1   # patched 0.3.1* (or ./experimental/nrtf-aww-cleanroom-v0_3_0)
```

Each package uses its own import namespace (`rtf`, `rtf_v3`, `rtf_v4`, `nrtf_v2`, `nrtf_v3`) so they install side by side without symbol collisions.

---

## 2. Verified Usage Examples

### A. RTF `v0.4.0` (`relational-token-framework-v4`, recommended engineering API)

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

### B. RTF `v0.3.0` (`relational-token-framework-v3`, Phase 7 candidate)

```python
from rtf_v3 import RTFTokenizerV3

tok3 = RTFTokenizerV3(
    kind="atoms_v3", min_freq=1, byte_fallback=True,
    preserve_whitespace=True, split_subwords=True,
).fit_texts(["def f():\n    return 1\n"])
ids3 = tok3.encode_text("def g():\n    return 2\n")
assert tok3.decode_source(ids3) == "def g():\n    return 2\n"
```

### C. NRTF `v0.3.0` (`nrtf-aww-cleanroom-v3` — Non-Canonical Prototype)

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

### D. NRTF `v0.2.0` (`nrtf-aww-cleanroom-v2` — Phase 7 Non-Canonical Prototype)

```python
from nrtf_v2 import AwwCleanroomTokenizerV2, AwwTokenizerConfigV2

tok_n2 = AwwCleanroomTokenizerV2(
    AwwTokenizerConfigV2(min_freq=1, max_vocab_size=512)
).fit(["def add(a, b):\n    return a + b\n"])
ids_n2 = tok_n2.encode("def add(a, b):\n    return a + b\n")
assert tok_n2.decode(ids_n2) == "def add(a, b):\n    return a + b\n"
```

---

## 3. Running Tests

```powershell
pip install pytest
pytest rtf_engineering/rtf_v0_3_0/tests -q             # 5 passed
pytest rtf_engineering/rtf_v0_4_0/tests -q             # 5 passed
pytest rtf_engineering/rtf_v0_4_1/tests -q             # 6 passed
pytest experimental/nrtf-aww-cleanroom-v0_2_0/tests -q # 5 passed
pytest experimental/nrtf-aww-cleanroom-v0_3_0/tests -q # 4 passed
pytest experimental/nrtf-aww-cleanroom-v0_3_1/tests -q # 7 passed
```
