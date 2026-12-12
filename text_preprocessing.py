"""Small, transparent text cleanup helpers for chatbot questions."""

import re


# Lightweight Python-domain normalization for common plurals and paraphrases.
_TERM_ALIASES = {
    "lists": "list",
    "tuples": "tuple",
    "sets": "set",
    "dicts": "dictionary",
    "hashmap": "dictionary",
    "hashmaps": "dictionary",
    "functions": "function",
    "methods": "method",
    "classes": "class",
    "objects": "object",
    "strings": "string",
    "loops": "loop",
    "iterate": "loop",
    "iterating": "loop",
    "iteration": "loop",
    "repeat": "loop",
    "repeating": "loop",
    "exceptions": "exception",
    "errors": "error",
    "crash": "error",
    "crashes": "error",
    "bug": "error",
    "bugs": "error",
    "decorators": "decorator",
    "generators": "generator",
    "operators": "operator",
    "variables": "variable",
    "modules": "module",
    "packages": "package",
    "files": "file",
}


def preprocess_text(text: str) -> str:
    """Normalize text for lexical matching without removing Python symbols.

    The function lowercases text, replaces punctuation with spaces, and
    collapses repeated whitespace. It intentionally preserves underscores,
    digits, and operators so terms such as ``list_comp``, ``Python 3``, and
    ``==`` remain useful to later matching stages.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    normalized = text.lower().strip()
    normalized = re.sub(r"[^\w\s=<>+*/%-]", " ", normalized)
    return re.sub(r"\s+", " ", normalized).strip()


def preprocess_for_matching(text: str) -> str:
    """Normalize text and map common Python plurals/synonyms to canonical terms."""
    normalized = preprocess_text(text)
    if not normalized:
        return ""
    tokens = [_TERM_ALIASES.get(tok, tok) for tok in normalized.split()]
    return " ".join(tokens)
