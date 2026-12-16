from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import inspect
import json
import os
import platform
import sys
from pathlib import Path
from typing import Any


def signature(obj: Any) -> str:
    try:
        return str(inspect.signature(obj))
    except Exception as exc:  # builtin types and C callables may not expose signatures
        return f"UNAVAILABLE:{type(exc).__name__}"


def describe(obj: Any) -> dict[str, Any]:
    out: dict[str, Any] = {
        "name": getattr(obj, "__name__", type(obj).__name__),
        "qualname": getattr(obj, "__qualname__", None),
        "kind": "class" if inspect.isclass(obj) else ("function" if inspect.isfunction(obj) else "callable"),
        "signature": signature(obj),
        "doc": inspect.getdoc(obj),
        "module": getattr(obj, "__module__", None),
    }
    if inspect.isclass(obj):
        methods = []
        for name in dir(obj):
            if name.startswith("_"):
                continue
            member = getattr(obj, name)
            if callable(member):
                methods.append(describe(member))
        out["methods"] = methods
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--module", required=True)
    ap.add_argument("--distribution", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    module = importlib.import_module(args.module)
    module_file = str(module.__file__)
    normalized = module_file.replace("/", "\\")
    site_packages = "site-packages" in normalized
    source_tree = ("RTF_NRTF" in normalized) or ("NRTF_AWW_CLEANROOM_IMPLEMENTATION_001\\src" in normalized)
    dist = importlib.metadata.distribution(args.distribution)

    public = []
    for name in dir(module):
        if name.startswith("_"):
            continue
        obj = getattr(module, name)
        if inspect.isclass(obj) or inspect.isfunction(obj):
            public.append(describe(obj))

    payload = {
        "key": args.key,
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "cwd": os.getcwd(),
        "sys_path": sys.path,
        "module": args.module,
        "module_file": module_file,
        "module_file_in_site_packages": site_packages,
        "module_file_in_source_tree": source_tree,
        "distribution": {
            "name": dist.metadata["Name"],
            "version": dist.version,
            "location": str(dist.locate_file("")),
            "files": [str(f) for f in (dist.files or [])[:200]],
        },
        "module_version_attribute": getattr(module, "__version__", None),
        "public_classes_and_functions": public,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(json.dumps({
        "key": args.key,
        "module": args.module,
        "module_file": module_file,
        "distribution": dist.metadata["Name"],
        "version": dist.version,
        "site_packages": site_packages,
        "source_tree": source_tree,
        "public_count": len(public),
        "out": str(out),
    }, indent=2))


if __name__ == "__main__":
    main()
