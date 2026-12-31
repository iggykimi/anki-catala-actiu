"""Upgrading from the published v1.0.0 deck must keep progress and deliver every correction."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import genanki
import pytest
from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest
from apkg import RELEASED_APKG, Package, read_package

import scripts.build_deck as build_module
import scripts.models as models_module
from scripts.build_deck import build_deck
from scripts.models import DECK_ID


def matching_keys(package: Package) -> tuple[dict, dict, set[int]]:
    """Everything Anki uses to match an incoming note with one already studied."""
    notes = {note_id: (note.guid, note.model_id) for note_id, note in package.notes.items()}
    models = {
        model_id: {
            "name": model["name"],
            "type": model["type"],
            "fields": [field["name"] for field in model["flds"]],
            "templates": [template["name"] for template in model["tmpls"]],
        }
        for model_id, model in package.models.items()
    }
    return notes, models, package.deck_ids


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

    released_notes, released_models, released_decks = matching_keys(read_package(RELEASED_APKG))
    new_notes, new_models, new_decks = matching_keys(read_package(new_apkg))

    assert len(released_notes) == 870
    assert {note_id: new_notes.get(note_id) for note_id in released_notes} == released_notes
    assert {model_id: new_models.get(model_id) for model_id in released_models} == released_models
    assert new_decks == released_decks == {DECK_ID}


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
