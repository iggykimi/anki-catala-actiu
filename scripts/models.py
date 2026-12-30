"""Anki models, stable note GUIDs, and template loading for Català Actiu."""

from __future__ import annotations

from pathlib import Path

import genanki

ROOT_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT_DIR / "templates"

DECK_ID = 1948273610
DECK_NAME = "Català Actiu (ES↔CA)"

MODEL_PROD_ID = 1948273611
MODEL_BIDIR_ID = 1948273612
MODEL_CLOZE_ID = 1948273613

VOCAB_FIELDS = [
    {"name": "NoteID"},
    {"name": "CA"},
    {"name": "ES"},
    {"name": "Hint"},
    {"name": "POS"},
    {"name": "ExampleCA"},
    {"name": "ExampleES"},
    {"name": "Note"},
    {"name": "Category"},
]

CLOZE_FIELDS = [
    {"name": "Text"},
    {"name": "ES"},
    {"name": "GrammarTopic"},
    {"name": "Note"},
    {"name": "NoteID"},
    {"name": "Category"},
]


class StableNote(genanki.Note):
    """Anki note whose GUID is derived deterministically from its immutable ID."""

    def __init__(self, stable_id: str, **kwargs) -> None:
        self._stable_id = stable_id
        super().__init__(**kwargs)

    @property
    def guid(self) -> str:
        return genanki.guid_for("anki-catala-actiu-v1", self._stable_id)


def _read_template(filename: str) -> str:
    return (TEMPLATES_DIR / filename).read_text(encoding="utf-8")


def build_models() -> tuple[genanki.Model, genanki.Model, genanki.Model]:
    """Build and return the (prod_model, bidir_model, cloze_model) tuple."""
    css = _read_template("style.css")
    prod_qfmt = _read_template("prod_front.html")
    prod_afmt = _read_template("prod_back.html")
    rec_qfmt = _read_template("bidir_rec_front.html")
    rec_afmt = _read_template("bidir_rec_back.html")
    cloze_qfmt = _read_template("cloze_front.html")
    cloze_afmt = _read_template("cloze_back.html")

    prod_model = genanki.Model(
        model_id=MODEL_PROD_ID,
        name="Català Actiu — Producció (ES→CA)",
        fields=VOCAB_FIELDS,
        templates=[
            {
                "name": "Producció ES→CA",
                "qfmt": prod_qfmt,
                "afmt": prod_afmt,
            }
        ],
        css=css,
    )

    # Order is strict: Card 1 = Recognition (CA->ES), Card 2 = Production (ES->CA)
    # so Anki's "Bury siblings" always surfaces Recognition before Production.
    bidir_model = genanki.Model(
        model_id=MODEL_BIDIR_ID,
        name="Català Actiu — Bidireccional (CA↔ES)",
        fields=VOCAB_FIELDS,
        templates=[
            {
                "name": "Reconeixement CA→ES",
                "qfmt": rec_qfmt,
                "afmt": rec_afmt,
            },
            {
                "name": "Producció ES→CA",
                "qfmt": prod_qfmt,
                "afmt": prod_afmt,
            },
        ],
        css=css,
    )

    cloze_model = genanki.Model(
        model_id=MODEL_CLOZE_ID,
        name="Català Actiu — Gramàtica i Verbs (Cloze)",
        model_type=genanki.Model.CLOZE,
        fields=CLOZE_FIELDS,
        templates=[
            {
                "name": "Cloze",
                "qfmt": cloze_qfmt,
                "afmt": cloze_afmt,
            }
        ],
        css=css,
    )

    return prod_model, bidir_model, cloze_model
