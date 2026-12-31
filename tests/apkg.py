"""Read the notes and note types of an .apkg without Anki."""

from __future__ import annotations

import json
import sqlite3
import zipfile
from dataclasses import dataclass
from pathlib import Path

RELEASED_APKG = Path(__file__).parent / "fixtures" / "catala-actiu-v1.0.0.apkg"


@dataclass(frozen=True)
class PackagedNote:
    guid: str
    model_id: int
    fields: dict[str, str]
    tags: list[str]


@dataclass(frozen=True)
class Package:
    notes: dict[str, PackagedNote]  # by note id
    models: dict[int, dict]
    deck_ids: set[int]


def read_package(apkg: Path) -> Package:
    conn = sqlite3.connect(":memory:")
    try:
        with zipfile.ZipFile(apkg) as zf:
            conn.deserialize(zf.read("collection.anki2"))
        raw_models = json.loads(conn.execute("SELECT models FROM col").fetchone()[0])
        rows = conn.execute("SELECT guid, mid, flds, tags FROM notes").fetchall()
        deck_ids = {row[0] for row in conn.execute("SELECT DISTINCT did FROM cards")}
    finally:
        conn.close()

    models = {int(model_id): model for model_id, model in raw_models.items()}
    notes = {}
    for guid, model_id, values, tags in rows:
        names = [field["name"] for field in models[model_id]["flds"]]
        fields = dict(zip(names, values.split("\x1f"), strict=True))
        notes[fields["NoteID"]] = PackagedNote(guid, model_id, fields, tags.split())
    return Package(notes, models, deck_ids)
