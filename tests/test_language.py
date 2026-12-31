"""Language and card-front checks must catch the errors published in v1.0.0."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from apkg import RELEASED_APKG, read_package

from scripts.lexicon import DictionaryUnavailableError, ensure_dictionary
from scripts.validate import (
    DATA_DIR,
    LoadedNote,
    check_fronts_and_tags,
    check_language,
    expand_cloze,
    load_and_validate,
)

VOCABULARY_FIELDS = {
    "CA": "ca",
    "ES": "es",
    "Hint": "hint",
    "POS": "pos",
    "ExampleCA": "example_ca",
    "ExampleES": "example_es",
}


@pytest.fixture(scope="module")
def dictionary() -> Path:
    return ensure_dictionary()


@pytest.fixture(scope="module")
def released():
    return read_package(RELEASED_APKG)


@pytest.fixture(scope="module")
def released_notes(released) -> list[LoadedNote]:
    notes = []
    for note_id, packaged in released.notes.items():
        fields = packaged.fields
        if "Text" in fields:
            kind = "cloze"
            raw = {
                "cloze_ca": fields["Text"],
                "full_ca": expand_cloze(fields["Text"]),
                "grammar_topic": fields["GrammarTopic"],
            }
        else:
            kind = "prod"
            raw = {name: fields[field] for field, name in VOCABULARY_FIELDS.items()}
        raw["tags"] = [tag for tag in packaged.tags if not tag.startswith(("mod::", "tier::"))]
        notes.append(LoadedNote(note_id, "released", "released", kind, 1, raw))
    return notes


def test_current_data_passes_language_checks(dictionary: Path):
    notes, errors = load_and_validate(DATA_DIR)
    assert errors == []
    assert check_language(notes, dictionary) == []


def test_language_checks_catch_released_errors(released_notes, dictionary: Path):
    errors = check_language(released_notes, dictionary)

    misspelled = {re.match(r"[\w-]+", e)[0] for e in errors if "unknown word" in e}
    assert misspelled == {"casa-051", "emoc-051"}  # Córre, tonteria
    unused = {re.match(r"[\w-]+", e)[0] for e in errors if "does not use" in e}
    assert unused == {"ciut-028", "fein-045", "fals-043", "fals-065", "colq-054", "conn-056"}


def test_front_checks_catch_released_errors(released, released_notes):
    fronts = {
        template["name"]: template["qfmt"]
        for model in released.models.values()
        for template in model["tmpls"]
    }
    errors = check_fronts_and_tags(released_notes, fronts["Cloze"], fronts["Producció ES→CA"])

    assert sum("shows the answer" in error for error in errors) == 57
    assert sum("reveals the noun's gender" in error for error in errors) == 1
    assert sum("gives away" in error for error in errors) == 44
    assert sum("tells the gender" in error for error in errors) == 22
    assert sum("unknown tag" in error for error in errors) == 26
    assert sum("'genere' is missing" in error for error in errors) == 33


@pytest.mark.parametrize("failure", ["missing", "tampered"])
def test_unavailable_dictionary_is_an_error(failure: str, tmp_path: Path):
    source = tmp_path / "source.txt"
    if failure == "tampered":
        source.write_text("sóc ser VSIP1S00\n", encoding="utf-8")
    cached = tmp_path / "cached.txt"

    with pytest.raises(DictionaryUnavailableError, match="NOT checked"):
        ensure_dictionary(cached, source.as_uri())
    assert not cached.exists()
