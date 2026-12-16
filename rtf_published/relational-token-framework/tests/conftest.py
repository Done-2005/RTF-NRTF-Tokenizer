"""pytest configuration: pin THIS package's src as authoritative rtf.

The repository contains several rtf copies (historical root rtf/,
pkg/src, pkg/build/lib). This suite must exercise the packaged tree
shipped in packages/relational_token_framework/src, so pkg/src is
imported here, at conftest time, before any test module runs: once
`rtf` is in sys.modules, later sys.path edits cannot change which
files are used.
"""
import os
import sys
from pathlib import Path

_PKG_SRC = os.path.abspath(
    os.path.join(os.path.dirname(__file__), os.pardir, "src"))

# Drop any earlier copy of this path so the guard below cannot be
# skipped by a differently-spelled-but-equivalent entry.
sys.path[:] = [p for p in sys.path
               if os.path.abspath(p or os.curdir) != _PKG_SRC]
sys.path.insert(0, _PKG_SRC)

import rtf  # noqa: E402,F401

_AUTHORITATIVE_RTF = (Path(_PKG_SRC) / "rtf").resolve()
_RTF_FILE = Path(rtf.__file__).resolve()
_WORKSPACE = Path(__file__).resolve().parents[3]

assert _RTF_FILE.parent == _AUTHORITATIVE_RTF, (
    "non-authoritative rtf imported by pytest "
    "(workspace shadowing or wrong install): "
    f"expected={_AUTHORITATIVE_RTF}; actual={_RTF_FILE}; "
    f"workspace={_WORKSPACE}"
)
assert rtf.__version__ == "0.2.1", (
    "wrong rtf version under pytest: "
    f"expected='0.2.1', got {rtf.__version__!r} from {_RTF_FILE}"
)
