# RTF-NRTF-Tokenizer

**Official home for Relational Token Framework (RTF) and experimental NRTF tokenizer implementations, technical specifications, API documentation, and unit tests.**

| Repository | Primary Purpose | Live GitHub Repository | Verified Base Commit (before Option 1 documentation update) |
|---|---|---|---|
| **A: RTF-NRTF-Tokenizer** *(this repo)* | **Download and use the approved tokenizer** | [Done-2005/RTF-NRTF-Tokenizer](https://github.com/Done-2005/RTF-NRTF-Tokenizer) | `3ac8b213c170e3e5c92d7411bfc7636ada9b9438` |
| **B: TBAF-Evidence** *(planned future name: `TBAF-Evidence-Archive`)* | **Inspect the research evidence** | [Done-2005/TBAF-Evidence](https://github.com/Done-2005/TBAF-Evidence) | `8cb875a18b4b2be325b410cd87239dcf97e5395f` |
| **C: TBAF-Benchmarking** *(planned future name: `TBAF-Benchmarking-Tools`)* | **Develop and run the benchmarking tools** | [Done-2005/TBAF-Benchmarking](https://github.com/Done-2005/TBAF-Benchmarking) | `4fe41c8ecfbb13104f733215a960519795d399a1` |

## Reproduce the Research

Use the unified reproduction CLI in **Repository C (`Done-2005/TBAF-Benchmarking`)** after cloning all three repositories side-by-side:
- **Guide & Matrix:** [`REPRODUCTION_GUIDE.md`](https://github.com/Done-2005/TBAF-Benchmarking/blob/main/REPRODUCTION_GUIDE.md) · [`REPRODUCIBILITY_MATRIX.md`](https://github.com/Done-2005/TBAF-Benchmarking/blob/main/REPRODUCIBILITY_MATRIX.md)
- **Canonical `RTF 0.2.1` unit tests:** `python reproduce.py --task tokenizer-rtf-021` (or `python reproduce.py --all`)
- **Engineering (`0.3.0 / 0.4.0 / 0.4.1`) & non-canonical NRTF prototype tests:** `python reproduce.py --phase phase7` · `--phase phase8` *(unit tests only; do not attribute engineering benchmark results to `RTF 0.2.1`)*

---

## Primary Approved Release: `RTF 0.2.1`

> [!IMPORTANT]
> **`RTF 0.2.1`** (`relational-token-framework==0.2.1`, import namespace `rtf`) is the **sole formally approved canonical baseline release**. No newer version has been promoted to canonical status. All later Python and Rust versions in this repository are either **engineering/patch lines** or **non-canonical internal prototypes**.

### Install the Approved Release (`RTF 0.2.1`)

Requires Python `>= 3.10` (stdlib only; zero required runtime dependencies):

```powershell
git clone https://github.com/Done-2005/RTF-NRTF-Tokenizer.git
cd RTF-NRTF-Tokenizer
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Linux/macOS: source .venv/bin/activate
pip install --no-deps ./rtf_published/relational-token-framework
```

> **Download format note:** No pre-built `.whl` files or GitHub Releases are currently published in this repository. All versions listed below are available directly as **source-directory installs** after `git clone` (via `pip install --no-deps ./<package-dir>`).

> **Documentation note (frozen package preserved verbatim):** The frozen package's internal `rtf_published/relational-token-framework/README.md` retains its original `0.2.0` heading and PyPI install example unmodified for provenance; `pyproject.toml` declares `version = "0.2.1"`. Use the local repository install command above to install the exact preserved `0.2.1` package.

### Quickstart (`RTF 0.2.1`)

```python
from rtf import RTF, RTFTokenizer

# DB-free text tokenizer
tok = RTFTokenizer(kind="atoms").fit_texts(
    ["def add(a, b): return a + b", "The cat sat.", "10 + 32 = 42"],
    ["python", "english", "math"],
)
ids = tok.encode_text("a = 2 + 3", "python")
print(tok.decode_atoms(ids))

# Full in-memory corpus workflow
m = RTF()
m.add_text("def add(a, b):\n    return a + b", language="python")
tok_s = m.fit_tokenizer("structured")
print(tok_s.decode(tok_s.encode_document(1))[:6])
```

### Canonical Release Resources

- **Package & source:** [`rtf_published/relational-token-framework/`](rtf_published/relational-token-framework/)
- **Package metadata:** [`pyproject.toml`](rtf_published/relational-token-framework/pyproject.toml) (`relational-token-framework==0.2.1`)
- **API overview & original docs:** [`rtf_published/relational-token-framework/README.md`](rtf_published/relational-token-framework/README.md) · [`CHANGELOG.md`](rtf_published/relational-token-framework/CHANGELOG.md) · [`LICENSE`](rtf_published/relational-token-framework/LICENSE)
- **Examples:** [`rtf_published/relational-token-framework/examples/`](rtf_published/relational-token-framework/examples/)
- **Unit tests:** [`rtf_published/relational-token-framework/tests/`](rtf_published/relational-token-framework/tests/)
- **Full install guide & side-by-side non-canonical examples:** [`INSTALL_AND_QUICKSTART.md`](INSTALL_AND_QUICKSTART.md)

---

## Complete Version & Status Matrix

| Track | Path | Package / Crate | Version | Import | Governance Status |
|---|---|---|---|---|---|
| **Canonical RTF** | [`rtf_published/relational-token-framework/`](rtf_published/relational-token-framework/) | `relational-token-framework` | **`0.2.1`** | `rtf` | **Approved canonical baseline** |
| Engineering RTF (Phase 7) | [`rtf_engineering/rtf_v0_3_0/`](rtf_engineering/rtf_v0_3_0/) | `relational-token-framework-v3` | `0.3.0` | `rtf_v3` | Engineering only (not promoted) |
| Engineering RTF (Phase 8) | [`rtf_engineering/rtf_v0_4_0/`](rtf_engineering/rtf_v0_4_0/) | `relational-token-framework-v4` | `0.4.0` | `rtf_v4` | Engineering only (not promoted) |
| Engineering RTF (Patch) | [`rtf_engineering/rtf_v0_4_1/`](rtf_engineering/rtf_v0_4_1/) | `relational-token-framework-v4` | `0.4.1` | `rtf_v4` | Bounded engineering patch (not promoted) |
| Engineering Rust RTF | [`rust/rtf_v4_rs/`](rust/rtf_v4_rs/) | `rtf_v4_rs` | `0.4.1` | Rust crate | Engineering Rust port (not promoted) |
| **Experimental NRTF (v0.1.0)** | [`experimental/nrtf-aww-cleanroom-prototype/`](experimental/nrtf-aww-cleanroom-prototype/) | `nrtf-aww-cleanroom-prototype` | `0.1.0` | — | **Non-canonical internal prototype** *(historical; contains 167 embedded evidence files mirrored in Repo B)* |
| Experimental NRTF (Phase 7) | [`experimental/nrtf-aww-cleanroom-v0_2_0/`](experimental/nrtf-aww-cleanroom-v0_2_0/) | `nrtf-aww-cleanroom-v2` | `0.2.0` | `nrtf_v2` | **Non-canonical internal prototype** (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`) |
| Experimental NRTF (Phase 8) | [`experimental/nrtf-aww-cleanroom-v0_3_0/`](experimental/nrtf-aww-cleanroom-v0_3_0/) | `nrtf-aww-cleanroom-v3` | `0.3.0` | `nrtf_v3` | **Non-canonical internal prototype** (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`) |
| Experimental NRTF (Patch) | [`experimental/nrtf-aww-cleanroom-v0_3_1/`](experimental/nrtf-aww-cleanroom-v0_3_1/) | `nrtf-aww-cleanroom-v3` | `0.3.1` | `nrtf_v3` | **Non-canonical internal prototype** (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`) |
| Experimental Rust NRTF | [`rust/nrtf_v3_rs/`](rust/nrtf_v3_rs/) | `nrtf_v3_rs` | `0.3.1` | Rust crate | **Non-canonical Rust prototype** |

> **Governance note:** Do not assume the numerically newest version is the approved release. See [`PHASE7_PHASE8_VERSION_GOVERNANCE.md`](PHASE7_PHASE8_VERSION_GOVERNANCE.md) for the full governance statement.

---

## Navigation, Provenance & Checksums

| Document | Purpose |
|---|---|
| [`INSTALL_AND_QUICKSTART.md`](INSTALL_AND_QUICKSTART.md) | Primary `RTF 0.2.1` install plus clearly separated engineering, experimental, and pytest commands |
| [`PHASE7_PHASE8_VERSION_GOVERNANCE.md`](PHASE7_PHASE8_VERSION_GOVERNANCE.md) | Formal canonical vs engineering vs non-canonical NRTF governance notice |
| [`REPOSITORY_NAVIGATION.md`](REPOSITORY_NAVIGATION.md) | Cross-repository navigation table and commit traceability |
| [`MIGRATION_PROVENANCE_REGISTER.csv`](MIGRATION_PROVENANCE_REGISTER.csv) | Source repo, commit SHA, destination path, size, and SHA-256 provenance for migrated files |
| [`PUBLICATION_SAFETY_REDACTION_NOTE.md`](PUBLICATION_SAFETY_REDACTION_NOTE.md) | Documentation of `<workspace>` path redactions in historical publication copies |

## What Does NOT Belong Here (Legacy Copy-First Notice)

Historical benchmark outputs, CSVs, JSON results, diagnostic reports, and charts belong in **Repository B (`TBAF-Evidence`)**. General benchmarking harnesses, Rust CLI runners, `BPE_2K` comparison crates, and chart scripts belong in **Repository C (`TBAF-Benchmarking`)**.

> **Copy-First Archive Status:** Legacy directories currently retained here — `RTF_NRTF_RUST_BPE_BENCHMARK_001/`, `RTF_NRTF_PYTHON_BPE_BENCHMARK_001/`, `RTF_NRTF_PYTHON_BENCHMARK_DIAGNOSTICS_001/`, `docs/`, and the `167` embedded prototype evidence files inside `experimental/nrtf-aww-cleanroom-prototype/evidence/` — are **NOT** the primary purpose of this repository. Verified copies are preserved in **Repository B (`TBAF-Evidence`)**. Original copies remain here untouched pending explicit separate cleanup approval.

## Governance Summary

- `RTF 0.2.1` remains the canonical published baseline version.
- `RTF 0.3.0`, `0.4.0`, `0.4.1`, and `rust/rtf_v4_rs` (`0.4.1`) remain engineering-only (not promoted).
- `NRTF 0.1.0*`, `0.2.0*`, `0.3.0*`, `0.3.1*`, and `rust/nrtf_v3_rs` (`0.3.1*`) remain non-canonical internal prototypes (`G14 PARTIAL`, `P8-CLM-08 NOT_VALIDATED`).
- No tokenizer promotion, Phase 9 authorization, or Phase 11 work is performed by this documentation update.
