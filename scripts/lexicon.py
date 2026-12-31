"""Spelling and example checks against Softcatalà's Catalan dictionary (LGPL 2.1 / GPL 2).

The dictionary is a development tool: it is downloaded once to .cache/ and never packaged.
"""

from __future__ import annotations

import gzip
import hashlib
import http.client
import re
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

# Release v3.0.9 of https://github.com/Softcatala/catalan-dict-tools, addressed by commit.
DICTIONARY_URL = (
    "https://raw.githubusercontent.com/Softcatala/catalan-dict-tools/"
    "e39645fabcc2a18d12aacb53695fa7f5e8672baa/resultats/lt/diccionari.txt"
)
DICTIONARY_SHA256 = "b08cad865900613542cf65f7b71805f34bd0f0c2f4f57e60b52a26f36dc72d32"
DICTIONARY_PATH = ROOT_DIR / ".cache" / "softcatala-dictionary-3.0.9.txt"

WORD_PATTERN = re.compile(r"[^\W\d_]+(?:·[^\W\d_]+)*")
ELIDED_FORMS = {"d", "l", "m", "n", "s", "t", "ns", "ls", "ne"}
# Correct words missing from the dictionary, or listed there only inside a set phrase.
EXTRA_WORDS = {
    "anki",
    "debò",  # de debò
    "gom",  # de gom a gom
    "sèrio",  # en sèrio, taught as colloquial
    "sisplau",
}
FUNCTION_WORDS = ELIDED_FORMS | set(
    """
    a al als amb de del dels el els en em es et ho hi i la les li me no o per que se te
    un una uns unes
    """.split()  # noqa: SIM905 - a one-item-per-line list is unreadable
)


class DictionaryUnavailableError(RuntimeError):
    """The pinned dictionary could not be obtained, so the language checks cannot run."""


def _has_expected_checksum(content: bytes) -> bool:
    return hashlib.sha256(content).hexdigest() == DICTIONARY_SHA256


def ensure_dictionary(path: Path = DICTIONARY_PATH, url: str = DICTIONARY_URL) -> Path:
    """Return the local dictionary, downloading and verifying it when needed."""
    if path.exists() and _has_expected_checksum(path.read_bytes()):
        return path

    request = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            content = response.read()
            if response.headers.get("Content-Encoding") == "gzip":
                content = gzip.decompress(content)
    except (OSError, EOFError, http.client.HTTPException) as exc:
        raise DictionaryUnavailableError(
            f"spelling and examples were NOT checked: cannot download {url} ({exc})"
        ) from exc
    if not _has_expected_checksum(content):
        raise DictionaryUnavailableError(
            f"spelling and examples were NOT checked: unexpected SHA-256 for {url}"
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".part")
    partial.write_bytes(content)
    partial.replace(path)
    return path


def tokenize(text: str) -> list[str]:
    """Split Catalan text into lowercase words, separating apostrophes and hyphens."""
    return WORD_PATTERN.findall(text.lower())


def load_lemmas(words: set[str], path: Path) -> dict[str, set[str]]:
    """Map each word found in the dictionary to its possible lemmas."""
    lemmas: dict[str, set[str]] = {}
    with path.open(encoding="utf-8") as lines:
        for line in lines:
            form, lemma, _tag = line.split(" ")
            form = form.lower()
            if form in words:
                lemmas.setdefault(form, set()).add(lemma.lower())
    return lemmas


def find_unknown_words(text: str, lemmas: dict[str, set[str]]) -> list[str]:
    """Return the words of a Catalan text that the dictionary does not list."""
    known = ELIDED_FORMS | EXTRA_WORDS
    return [word for word in tokenize(text) if word not in lemmas and word not in known]


def example_uses_answer(answer: str, example: str, lemmas: dict[str, set[str]]) -> bool:
    """Tell whether the example contains every key word of one of the answer's variants."""

    def with_lemmas(word: str) -> set[str]:
        return {word} | lemmas.get(word, set())

    example_words: set[str] = set().union(*map(with_lemmas, tokenize(example)))
    for variant in answer.split(" / "):
        fixed_part = re.sub(r"\(.*?\)|\+.*", "", variant)
        words = tokenize(fixed_part)
        key_words = [word for word in words if word not in FUNCTION_WORDS] or words
        if all(with_lemmas(word) & example_words for word in key_words):
            return True
    return False
