"""Upgrading from the published v1.0.0 deck must keep progress and deliver every correction."""

from __future__ import annotations

import json
import sqlite3
import zipfile
from dataclasses import dataclass
from pathlib import Path

import genanki
import pytest
from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest

import scripts.build_deck as build_module
import scripts.models as models_module
from scripts.build_deck import build_deck
from scripts.models import DECK_ID

RELEASED_APKG = Path(__file__).parent / "fixtures" / "catala-actiu-v1.0.0.apkg"


@dataclass(frozen=True)
class PackageLayout:
    """Everything Anki uses to match an incoming note with one already studied."""

    notes: dict[str, tuple[str, int]]  # note id -> (GUID, model id)
    models: dict[int, dict]  # model id -> name, type, field names and template names
    deck_ids: set[int]


def read_layout(apkg: Path, tmp_path: Path) -> PackageLayout:
    db_file = tmp_path / f"{apkg.stem}.anki2"
    with zipfile.ZipFile(apkg) as zf:
        db_file.write_bytes(zf.read("collection.anki2"))
    conn = sqlite3.connect(db_file)
    try:
        raw_models = json.loads(conn.execute("SELECT models FROM col").fetchone()[0])
        rows = conn.execute("SELECT guid, mid, flds FROM notes").fetchall()
        deck_ids = {row[0] for row in conn.execute("SELECT DISTINCT did FROM cards")}
    finally:
        conn.close()

    models = {
        int(model_id): {
            "name": model["name"],
            "type": model["type"],
            "fields": [field["name"] for field in model["flds"]],
            "templates": [template["name"] for template in model["tmpls"]],
        }
        for model_id, model in raw_models.items()
    }
    notes = {}
    for guid, model_id, fields in rows:
        id_index = models[model_id]["fields"].index("NoteID")
        notes[fields.split("\x1f")[id_index]] = (guid, model_id)
    return PackageLayout(notes, models, deck_ids)


@dataclass(frozen=True)
class UpgradeResult:
    updated: int
    not_updated: int
    notes: int
    cards_with_progress: int


def simulate_upgrade(new_apkg: Path, tmp_path: Path) -> UpgradeResult:
    """Import v1.0.0 in a real Anki collection, review every card, then import new_apkg."""
    col = Collection(str(tmp_path / "user.anki2"))

    def import_package(path: Path):
        request = ImportAnkiPackageRequest(
            package_path=str(path), options=ImportAnkiPackageOptions()
        )
        return col.import_anki_package(request).log

    try:
        import_package(RELEASED_APKG)
        col.db.execute("UPDATE cards SET type=2, queue=2, ivl=30, reps=5, due=100")
        log = import_package(new_apkg)
        return UpgradeResult(
            updated=len(log.updated),
            not_updated=len(log.conflicting) + len(log.duplicate),
            notes=col.db.scalar("SELECT COUNT(*) FROM notes"),
            cards_with_progress=col.db.scalar(
                "SELECT COUNT(*) FROM cards WHERE ivl=30 AND reps=5 AND type=2"
            ),
        )
    finally:
        col.close()


def test_released_notes_keep_guid_model_fields_and_templates(tmp_path: Path):
    new_apkg = tmp_path / "new.apkg"
    build_deck(output_path=new_apkg, stats_path=None)

    released = read_layout(RELEASED_APKG, tmp_path)
    new = read_layout(new_apkg, tmp_path)

    assert len(released.notes) == 870
    assert {note_id: new.notes.get(note_id) for note_id in released.notes} == released.notes
    assert {model_id: new.models.get(model_id) for model_id in released.models} == released.models
    assert new.deck_ids == released.deck_ids == {DECK_ID}


def test_upgrade_keeps_progress_and_updates_every_released_note(tmp_path: Path):
    new_apkg = tmp_path / "new.apkg"
    stats = build_deck(output_path=new_apkg, stats_path=None)

    result = simulate_upgrade(new_apkg, tmp_path)

    assert result == UpgradeResult(
        updated=870, not_updated=0, notes=stats["total_notes"], cards_with_progress=1208
    )


def test_upgrade_check_detects_an_added_field(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Adding a field leaves existing vocabulary notes without corrections."""
    original = build_module.to_genanki_note

    def with_extra_field(*args):
        note = original(*args)
        if len(note.fields) == len(models_module.VOCAB_FIELDS) - 1:
            note.fields.append("")
        return note

    monkeypatch.setattr(
        models_module, "VOCAB_FIELDS", [*models_module.VOCAB_FIELDS, {"name": "Audio"}]
    )
    monkeypatch.setattr(build_module, "to_genanki_note", with_extra_field)
    new_apkg = tmp_path / "mutated.apkg"
    build_deck(output_path=new_apkg, stats_path=None)

    assert simulate_upgrade(new_apkg, tmp_path).not_updated == 700


def test_upgrade_check_detects_a_changed_guid_seed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Changing the GUID seed duplicates the whole deck."""
    monkeypatch.setattr(
        models_module.StableNote,
        "guid",
        property(lambda note: genanki.guid_for("another-seed", note._stable_id)),
    )
    new_apkg = tmp_path / "mutated.apkg"
    stats = build_deck(output_path=new_apkg, stats_path=None)

    assert simulate_upgrade(new_apkg, tmp_path).notes == 870 + stats["total_notes"]
