"""Regression tests for the authorized Copy-3 controlled remediation.

Covers P1 domain detection, P2b additive filename reachability, and P5
canonical literal-colon projection.
"""
import inspect

from rtf import CanonicalTokenizer, RTFTokenizer
from rtf.tokenization.domains import detect_domain, tokenize_text

PROSE = "For the record, if anything changes, print this report."
CODE = "def add(x, y):\n    return x + y"
SHORT_CODE = "for i in range(3): print(i)"
MATH = "E=mc^2"
AMBIGUOUS = "x = y"
TEX = "Let $E = mc^2$ and $a^2 + b^2 = c^2$."
TEX_PLAIN = "A short note about equations and proofs."


# --- P1: domain detection ---------------------------------------------


def test_p1_ordinary_prose_is_not_python_false_positive():
    assert detect_domain(PROSE) == "english"


def test_p1_symbolic_math_expression_detected():
    assert detect_domain(MATH) == "math"


def test_p1_strong_python_declaration_still_detected():
    assert detect_domain(CODE) == "python"


def test_p1_short_code_fragment_without_strong_evidence_is_conservative():
    # Bare for/range/print are deliberately not Python evidence after P1.
    # Explicit language= remains the authoritative escape hatch.
    assert detect_domain(SHORT_CODE) == "english"


def test_p1_ambiguous_assignment_boundary_is_recorded():
    # Documented conservative boundary: a symbolic assignment is treated as
    # math unless the caller supplies an explicit language hint.
    assert detect_domain(AMBIGUOUS) == "math"


def test_p1_explicit_language_override_is_preserved():
    assert tokenize_text(TEX, "math")[0] == "math"

    portable = RTFTokenizer(kind="atoms").fit_texts([TEX], ["math"])
    assert portable.decode(portable.encode_text(TEX, language="math"))[0] == "T:MATH"

    canonical = CanonicalTokenizer().fit_texts([TEX], ["math"])
    assert canonical.decode(canonical.encode_text(TEX, language="math"))[2:4] == [
        "T:", "MATH"]


# --- P5: canonical literal-colon projection ---------------------------


def test_p5_structural_colon_remains_excluded():
    ct = CanonicalTokenizer().fit()
    stream = ["Q", ":", "T:", "PYTHON", "E", "ASK", "MEANING"]
    triples = ct.decode_triples(ct.encode(stream))
    assert ("", ":", "ANSWER") not in triples
    assert triples[0] == ("T:", "", "TAG")


def test_p5_literal_v_colon_is_retained():
    ct = CanonicalTokenizer().fit()
    stream = ["Q", ":", "T:", "PYTHON", "V:", ":", "E", "ASK", "MEANING"]
    ids = ct.encode(stream)
    assert ct.decode(ids) == stream + ["<eos>"]
    triples = ct.decode_triples(ids)
    assert ("V:", "", "CONTENT") in triples
    assert ("", ":", "ANSWER") in triples


def test_p5_literal_n_colon_is_retained():
    ct = CanonicalTokenizer().fit()
    stream = ["Q", ":", "T:", "ARITHMETIC", "N:", ":", "E", "ASK", "ARITHMETIC"]
    triples = ct.decode_triples(ct.encode(stream))
    assert ("N:", "", "CONTENT") in triples
    assert ("", ":", "ANSWER") in triples


def test_p5_non_colon_projection_unchanged():
    ct = CanonicalTokenizer().fit()
    stream = ["Q", ":", "T:", "PYTHON", "V:", "PYTHON", "E", "ASK", "MEANING"]
    triples = ct.decode_triples(ct.encode(stream))
    assert triples == [
        ("T:", "", "TAG"),
        ("", "PYTHON", "ANSWER"),
        ("V:", "", "CONTENT"),
        ("", "PYTHON", "ANSWER"),
        ("MEANING", "", "CATEGORY"),
    ]


# --- P2b: additive keyword-only filename API ---------------------------


def _tag(symbols):
    if symbols[0].startswith("T:") and len(symbols[0]) > 2:
        return symbols[0][2:]
    if symbols[:3] == ["Q", ":", "T:"]:
        return symbols[3]
    raise AssertionError(f"no domain tag in {symbols!r}")


def test_p2b_signatures_are_keyword_only():
    portable_encode = str(inspect.signature(RTFTokenizer.encode_text))
    portable_fit = str(inspect.signature(RTFTokenizer.fit_texts))
    canonical_encode = str(inspect.signature(CanonicalTokenizer.encode_text))
    canonical_fit = str(inspect.signature(CanonicalTokenizer.fit_texts))
    for signature in (portable_encode, canonical_encode):
        assert "*," in signature or "*" in signature
        assert "filename" in signature
        assert "filename" in signature and "= None" in signature
    for signature in (portable_fit, canonical_fit):
        assert "*," in signature or "*" in signature
        assert "filenames" in signature
    assert not hasattr(RTFTokenizer, "encode")


def test_p2b_filename_reachability_on_both_pathways():
    texts = [CODE, TEX_PLAIN, PROSE]
    langs = ["python", "math", "english"]
    portable = RTFTokenizer(kind="atoms").fit_texts(texts, langs)
    canonical = CanonicalTokenizer().fit_texts(texts, langs)

    assert _tag(portable.decode(portable.encode_text(TEX_PLAIN))) == "ENGLISH"
    assert _tag(portable.decode(portable.encode_text(
        TEX_PLAIN, filename="paper.tex"))) == "MATH"
    assert _tag(canonical.decode(canonical.encode_text(TEX_PLAIN))) == "ENGLISH"
    assert _tag(canonical.decode(canonical.encode_text(
        TEX_PLAIN, filename="paper.tex"))) == "MATH"


def test_p2b_explicit_language_takes_precedence_over_filename():
    portable = RTFTokenizer(kind="atoms").fit_texts([TEX], ["english"])
    canonical = CanonicalTokenizer().fit_texts([TEX], ["english"])
    for tokenizer in (portable, canonical):
        syms = tokenizer.decode(tokenizer.encode_text(
            TEX, language="english", filename="paper.tex"))
        assert _tag(syms) == "ENGLISH"


def test_p2b_fit_texts_filenames_are_forwarded_consistently():
    texts = [CODE, TEX, PROSE]
    names = ["main.py", "paper.tex", "notes.txt"]
    portable = RTFTokenizer(kind="atoms").fit_texts(texts, filenames=names)
    canonical = CanonicalTokenizer().fit_texts(texts, filenames=names)
    portable_tags = [
        _tag(portable.decode(portable.encode_text(text, filename=name)))
        for text, name in zip(texts, names)
    ]
    canonical_tags = [
        _tag(canonical.decode(canonical.encode_text(text, filename=name)))
        for text, name in zip(texts, names)
    ]
    assert portable_tags == ["PYTHON", "MATH", "ENGLISH"]
    assert canonical_tags == ["PYTHON", "MATH", "ENGLISH"]


def test_p2b_bare_filename_string_applies_to_all_texts():
    portable = RTFTokenizer(kind="atoms").fit_texts(
        [TEX, TEX], filenames="paper.tex")
    canonical = CanonicalTokenizer().fit_texts(
        [TEX, TEX], filenames="paper.tex")
    for tokenizer in (portable, canonical):
        assert all(
            _tag(tokenizer.decode(
                tokenizer.encode_text(TEX, filename="paper.tex"))) == "MATH"
            for _ in range(2))
