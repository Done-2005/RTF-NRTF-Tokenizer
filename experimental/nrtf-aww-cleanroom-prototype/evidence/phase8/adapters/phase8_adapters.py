from __future__ import annotations

from pathlib import Path
from typing import Any


class AwwAdapter:
    """Adapter over the installed nrtf_aww_cleanroom wheel API."""

    name = "nrtf_aww_cleanroom"

    def __init__(self) -> None:
        import nrtf_aww_cleanroom as pkg

        self._assert_installed(pkg.__file__, "nrtf_aww_cleanroom")
        self.pkg = pkg
        self.tok = pkg.AwwCleanroomTokenizer()

    @staticmethod
    def _assert_installed(module_file: str, module_name: str) -> None:
        p = str(module_file).replace("/", "\\")
        if "site-packages" not in p:
            raise RuntimeError(f"{module_name} did not resolve to site-packages: {module_file}")
        if "NRTF_AWW_CLEANROOM_IMPLEMENTATION_001\\src" in p or "RTF_NRTF" in p:
            raise RuntimeError(f"{module_name} resolved to a source workspace: {module_file}")

    def fit(self, texts: list[str]) -> None:
        self.tok.fit(texts)

    def encode(self, text: str) -> list[int]:
        return self.tok.encode(text, add_eos=True)

    def decode(self, ids: list[int]) -> str:
        return self.tok.decode(ids, skip_special=True, stop_at_eos=True)

    def decode_atoms(self, ids: list[int]) -> list[str]:
        return self.tok.decode(ids, skip_special=False, stop_at_eos=False).split()

    def validate(self) -> None:
        """The installed clean-room API exposes no guard method."""
        return None

    def save(self, path: Path) -> None:
        self.tok.save(path)

    @classmethod
    def load(cls, path: Path) -> "AwwAdapter":
        import nrtf_aww_cleanroom as pkg

        cls._assert_installed(pkg.__file__, "nrtf_aww_cleanroom")
        obj = cls()
        obj.tok = pkg.AwwCleanroomTokenizer.load(path)
        return obj

    @property
    def vocab_size(self) -> int:
        return self.tok.vocab_size

    @property
    def specials(self) -> dict[str, int]:
        m = self.tok.token_to_id
        return {k: m[k] for k in ("<pad>", "<unk>", "<eos>")}

    @property
    def eos_id(self) -> int:
        return self.specials["<eos>"]

    @property
    def pad_id(self) -> int:
        return self.specials["<pad>"]

    def oov_report(self, text: str) -> dict[str, Any]:
        ids = self.encode(text)
        body = ids[:-1] if ids and ids[-1] == self.eos_id else ids
        unk = sum(1 for i in body if i == self.specials["<unk>"])
        return {
            "total_units": len(body),
            "oov_count": unk,
            "oov_rate": (unk / len(body)) if body else None,
            "ids": ids,
        }

    def api_info(self) -> dict[str, Any]:
        return {
            "module": self.pkg.__name__,
            "module_file": self.pkg.__file__,
            "version": self.pkg.__version__,
            "vocab_construction": "fit(texts): NFC normalize, whitespace split, sorted unique words",
            "encode": "encode(text, add_eos=True)",
            "decode": "decode(ids, skip_special=True, stop_at_eos=True)",
            "specials": self.specials,
            "unknown_policy": self.tok.config.unknown_policy,
            "normalization": self.tok.config.normalization,
            "serialization": "deterministic JSON snapshot with SHA-256 integrity",
        }


class RtfAdapter:
    """Adapter over the installed frozen rtf wheel API (kind='atoms')."""

    name = "rtf_atoms"

    def __init__(self) -> None:
        import rtf as pkg

        self._assert_installed(pkg.__file__, "rtf")
        self.pkg = pkg
        self.tok = pkg.RTFTokenizer(kind="atoms")

    @staticmethod
    def _assert_installed(module_file: str, module_name: str) -> None:
        p = str(module_file).replace("/", "\\")
        if "site-packages" not in p:
            raise RuntimeError(f"{module_name} did not resolve to site-packages: {module_file}")
        if "RTF_NRTF" in p or "NRTF_AWW_CLEANROOM_IMPLEMENTATION_001\\src" in p:
            raise RuntimeError(f"{module_name} resolved to a source workspace: {module_file}")

    def fit(self, texts: list[str]) -> None:
        self.tok.fit_texts(texts)

    def encode(self, text: str) -> list[int]:
        return self.tok.encode_text(text)

    def decode(self, ids: list[int]) -> str:
        return " ".join(self.tok.decode(ids))

    def decode_atoms(self, ids: list[int]) -> list[str]:
        return self.tok.decode(ids)

    def validate(self) -> list[dict[str, Any]]:
        return self.tok.validate()

    def save(self, path: Path) -> None:
        self.tok.save(path)

    @classmethod
    def load(cls, path: Path) -> "RtfAdapter":
        import rtf as pkg

        cls._assert_installed(pkg.__file__, "rtf")
        obj = cls()
        obj.tok = pkg.RTFTokenizer.load(path)
        return obj

    @property
    def vocab_size(self) -> int:
        return len(self.tok.vocab())

    @property
    def specials(self) -> dict[str, int]:
        m = self.tok.vocab()
        return {k: m[k] for k in ("<pad>", "<unk>", "<eos>")}

    @property
    def eos_id(self) -> int:
        return self.specials["<eos>"]

    @property
    def pad_id(self) -> int:
        return self.specials["<pad>"]

    def oov_report(self, text: str) -> dict[str, Any]:
        rep = self.tok.encode_text_report(text)
        return {
            "total_units": rep.get("total_units"),
            "oov_count": rep.get("oov_count"),
            "oov_rate": rep.get("oov_rate"),
            "ids": rep.get("ids"),
        }

    def api_info(self) -> dict[str, Any]:
        import rtf as pkg

        return {
            "module": pkg.__name__,
            "module_file": pkg.__file__,
            "distribution": "relational-token-framework",
            "version": getattr(pkg, "__version__", "0.2.2rc1"),
            "tokenizer_kind": "atoms",
            "vocab_construction": "RTFTokenizer(kind='atoms').fit_texts(texts): [T,R,V] atom vocabulary",
            "encode": "encode_text(text) (EOS appended by installed tokenizer)",
            "decode": "decode(ids) -> list[str] atom symbols",
            "specials": self.specials,
            "serialization": "RTFTokenizer.save/load JSON",
            "note": "RTF token semantics are not assumed to match NRTF/AWW word tokens.",
        }


def get_adapter(name: str) -> Any:
    if name == "aww":
        return AwwAdapter
    if name == "rtf":
        return RtfAdapter
    raise ValueError(name)
