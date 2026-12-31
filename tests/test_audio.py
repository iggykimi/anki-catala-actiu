"""Audio must play on card backs only, and the sentences must be ready to be spoken."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest

from scripts.audio import PRONUNCIATIONS, clip_name, spoken_text
from scripts.build_deck import build_deck
from scripts.validate import load_and_validate


@pytest.fixture
def audio_dir(tmp_path: Path) -> Path:
    """A stand-in clip for each note: Anki copies media files without decoding them."""
    folder = tmp_path / "audio"
    folder.mkdir()
    for note in load_and_validate()[0]:
        (folder / clip_name(note)).write_bytes(f"clip of {note.id}".encode())
    return folder


def test_every_card_is_silent_on_the_front_and_plays_its_clip_on_the_back(
    tmp_path: Path, audio_dir: Path
):
    apkg = tmp_path / "new.apkg"
    stats = build_deck(output_path=apkg, stats_path=None, audio_dir=audio_dir)
    clips = {note.id: clip_name(note) for note in load_and_validate()[0]}

    col = Collection(str(tmp_path / "user.anki2"))
    try:
        col.import_anki_package(
            ImportAnkiPackageRequest(package_path=str(apkg), options=ImportAnkiPackageOptions())
        )
        cards = [col.get_card(card_id) for card_id in col.find_cards("")]
        noisy_fronts = [card.note()["NoteID"] for card in cards if card.question_av_tags()]
        wrong_backs = [
            card.note()["NoteID"]
            for card in cards
            if [tag.filename for tag in card.answer_av_tags()] != [clips[card.note()["NoteID"]]]
        ]
        missing_files = [name for name in clips.values() if not col.media.have(name)]
    finally:
        col.close()

    assert len(cards) == stats["total_cards"]
    assert (noisy_fronts, wrong_backs, missing_files) == ([], [], [])


def test_notes_without_a_clip_are_built_without_audio(tmp_path: Path, audio_dir: Path):
    next(audio_dir.iterdir()).unlink()
    stats = build_deck(output_path=tmp_path / "a.apkg", stats_path=None, audio_dir=audio_dir)
    assert stats["notes_with_audio"] == stats["total_notes"] - 1


def test_sentences_can_be_spoken():
    """Digits, symbols, abbreviations and cloze markup must be written out as words."""
    sentences = {note.id: spoken_text(note.raw) for note in load_and_validate()[0]}
    spoken = {note_id: re.sub(r"\[\[.*?\]\]", "", text) for note_id, text in sentences.items()}

    unspeakable = re.compile(
        r"[^\w\s'·.,;:!?—-]|[\d_]|\b(?!PDF\b)[A-Z]{2,}\b|\b(?:Sr|Sra|Dr|Dra)\."
    )
    assert {i: text for i, text in spoken.items() if unspeakable.search(text)} == {}

    corrected = " ".join(sentences.values())
    assert [w for w, phonemes in PRONUNCIATIONS.items() if f"[[{phonemes}" not in corrected] == []


def test_pronunciation_keeps_the_final_punctuation_with_the_word():
    assert spoken_text({"full_ca": "Compro Fruita."}) == "Compro [[fɾˈujtə.]]"
    assert spoken_text({"example_ca": "per plantar-hi"}) == "per plantar-hi"
