"""Automated tests for validation, IEC 2016 linter, interleaving, and .apkg output."""

from __future__ import annotations

import json
import sqlite3
import zipfile
from pathlib import Path

from scripts.build_deck import build_deck, interleave_notes
from scripts.validate import (
    DATA_DIR,
    compute_stats,
    find_iec_2016_violations,
    load_and_validate,
)


def test_iec_2016_linter_regression():
    """Pre-2016 abolished diacritics must be flagged; kept 15 diacritics must pass."""
    assert find_iec_2016_violations("Jo sóc de Barcelona") == ["sóc"]
    assert find_iec_2016_violations("Ell dóna el llibre i vénen demà") == ["dóna", "vénen"]
    assert find_iec_2016_violations("L'ós i el nét mengen bótes") == ["ós", "nét", "bótes"]

    valid_sentences = [
        "Jo soc de Barcelona i això és molt bo.",
        "La dona dona una poma al net i després venen tots.",
        "Bé, sí, què vols que et digui, més val així.",
        "Déu meu, quin món més petit; té un pèl al sòl i fa un ús estrany del sé.",
        "Vós teniu molta son, però ells són aquí.",
    ]
    for sent in valid_sentences:
        assert find_iec_2016_violations(sent) == [], f"Unexpected violation in {sent!r}"


def test_validate_all_yaml_data():
    """All 13 modules must validate cleanly and meet complete-deck volume targets."""
    notes, errors = load_and_validate(DATA_DIR)
    assert errors == [], "Validation errors:\n" + "\n".join(errors)

    stats = compute_stats(notes)
    assert len(stats["by_module"]) == 13
    assert stats["total_notes"] >= 800
    assert stats["total_cards"] >= 1100
    assert set(stats["by_kind"].keys()) == {"prod", "bidir", "cloze"}


def test_interleaving_prevents_long_same_module_runs():
    """Interleaving within each tier must avoid >2 consecutive notes from the same module
    until only one module remains at the tail."""
    notes, errors = load_and_validate(DATA_DIR)
    assert not errors

    ordered = interleave_notes(notes)
    assert len(ordered) == len(notes)

    for tier in (1, 2, 3):
        tier_seq = [n.module for n in ordered if n.tier == tier]
        # Ignore the final tail where fewer than 2 distinct modules remain
        for idx in range(len(tier_seq) - 2):
            remaining_distinct = len(set(tier_seq[idx:]))
            if remaining_distinct >= 2:
                assert not (tier_seq[idx] == tier_seq[idx + 1] == tier_seq[idx + 2]), (
                    f"Run of 3 identical modules ({tier_seq[idx]}) at tier {tier} index {idx}"
                )


def test_build_apkg_structure(tmp_path: Path):
    """Compiled .apkg must be a valid zip containing SQLite notes, cards, and unique GUIDs."""
    apkg_path = tmp_path / "test_catala.apkg"
    stats_path = tmp_path / "stats.json"

    stats = build_deck(DATA_DIR, apkg_path, stats_path)
    assert apkg_path.exists()
    assert apkg_path.stat().st_size > 10_000
    assert stats_path.exists()
    assert json.loads(stats_path.read_text(encoding="utf-8"))["total_notes"] == stats["total_notes"]

    with zipfile.ZipFile(apkg_path, "r") as zf:
        names = set(zf.namelist())
        db_name = "collection.anki21" if "collection.anki21" in names else "collection.anki2"
        assert db_name in names
        db_bytes = zf.read(db_name)

    db_file = tmp_path / db_name
    db_file.write_bytes(db_bytes)

    conn = sqlite3.connect(db_file)
    try:
        note_count = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
        card_count = conn.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
        guid_count = conn.execute("SELECT COUNT(DISTINCT guid) FROM notes").fetchone()[0]
    finally:
        conn.close()

    assert note_count == stats["total_notes"]
    assert card_count == stats["total_cards"]
    assert guid_count == note_count


def test_readme_figures_match_the_build(tmp_path: Path):
    stats_path = tmp_path / "stats.json"
    build_deck(output_path=tmp_path / "deck.apkg", stats_path=stats_path)
    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    readme = Path("README.md").read_text(encoding="utf-8")

    def spanish(number: int) -> str:
        return f"{number:,}".replace(",", ".")

    notes, cards = spanish(stats["total_notes"]), spanish(stats["total_cards"])
    expected = [
        f"con {cards} tarjetas de Anki",
        f"**{notes} notas → {cards} tarjetas**",
        f"| **{notes}** | **{cards}** |",
        f"{stats['by_kind']['prod']} notas enfocadas",
        f"{stats['by_kind']['bidir']} notas para",
        f"{stats['by_kind']['cloze']} notas con",
    ]
    for module in stats["by_module"].values():
        expected.append(f"{module['title']} | {module['notes']} | {module['cards']} |")
    assert [text for text in expected if text not in readme] == []
