"""Build and interleave the Català Actiu Anki deck (.apkg)."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import genanki

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.audio import AUDIO_DIR, clip_name
from scripts.models import DECK_ID, DECK_NAME, StableNote, build_models
from scripts.validate import DATA_DIR, LoadedNote, compute_stats, load_and_validate

DIST_DIR = ROOT_DIR / "dist"
DEFAULT_OUTPUT = DIST_DIR / "catala-actiu-es-ca.apkg"
STATS_OUTPUT = DIST_DIR / "stats.json"


def interleave_notes(notes: list[LoadedNote]) -> list[LoadedNote]:
    """Order notes by tier (1->2->3) and smooth-interleave across modules.

    Prevents semantic clustering interference (Tinkham/Waring/Nation) by
    mixing scenarios, false friends, colloquial phrases, and grammar cloze
    items using a deterministic deficit round-robin scheduler within each tier.
    """
    ordered: list[LoadedNote] = []
    for tier in (1, 2, 3):
        tier_notes = [n for n in notes if n.tier == tier]
        if not tier_notes:
            continue

        queues: dict[str, list[LoadedNote]] = defaultdict(list)
        for note in tier_notes:
            queues[note.module].append(note)

        # Deterministic ordering within each module queue
        for queue in queues.values():
            queue.sort(key=lambda n: n.id)

        module_names = sorted(queues.keys())
        initial_counts = {m: len(queues[m]) for m in module_names}
        total = len(tier_notes)
        emitted = {m: 0 for m in module_names}
        last_module: str | None = None

        for step in range(1, total + 1):
            available = [m for m in module_names if queues[m]]
            # Prefer a module different from the immediately preceding one if possible
            candidates = [m for m in available if m != last_module] or available

            # Deficit score: expected proportional emission minus actual emission
            best_mod = max(
                candidates,
                key=lambda m: (
                    (step * initial_counts[m]) / total - emitted[m],
                    -module_names.index(m),
                ),
            )
            ordered.append(queues[best_mod].pop(0))
            emitted[best_mod] += 1
            last_module = best_mod

    return ordered


def to_genanki_note(
    item: LoadedNote,
    prod_model: genanki.Model,
    bidir_model: genanki.Model,
    cloze_model: genanki.Model,
    position: int,
    clip: str | None = None,
) -> StableNote:
    """Convert a LoadedNote into a genanki StableNote shown at the given new-card position.

    The clip speaks the whole sentence, so it goes in a field that only card backs show.
    """
    sound = f"[sound:{clip}]" if clip else ""
    raw = item.raw
    tags = list(dict.fromkeys([*raw["tags"], f"mod::{item.module}", f"tier::{item.tier}"]))

    if item.kind in {"prod", "bidir"}:
        model = prod_model if item.kind == "prod" else bidir_model
        fields = [
            item.id,
            raw["ca"].strip(),
            raw["es"].strip(),
            str(raw.get("hint", "")).strip(),
            raw["pos"].strip(),
            f"{raw['example_ca'].strip()} {sound}".strip(),
            raw["example_es"].strip(),
            str(raw.get("note", "")).strip(),
            item.module_title,
        ]
    else:
        model = cloze_model
        fields = [
            raw["cloze_ca"].strip(),
            raw["es"].strip(),
            raw["grammar_topic"].strip(),
            f"{str(raw.get('note', '')).strip()} {sound}".strip(),
            item.id,
            item.module_title,
        ]

    return StableNote(
        stable_id=item.id,
        model=model,
        fields=fields,
        tags=tags,
        due=position,
    )


def build_deck(
    data_dir: Path = DATA_DIR,
    output_path: Path = DEFAULT_OUTPUT,
    stats_path: Path | None = STATS_OUTPUT,
    audio_dir: Path | None = None,
) -> dict:
    """Validate YAML data, build interleaved Anki .apkg, and write stats.

    Notes whose clip is in audio_dir get audio; the others are built without it.
    """
    notes, errors = load_and_validate(data_dir)
    if errors:
        raise ValueError("Validation failed:\n" + "\n".join(errors))

    interleaved = interleave_notes(notes)
    prod_model, bidir_model, cloze_model = build_models()
    deck = genanki.Deck(deck_id=DECK_ID, name=DECK_NAME)

    clips: list[Path] = []
    for position, item in enumerate(interleaved, start=1):
        clip = audio_dir / clip_name(item) if audio_dir else None
        if clip and clip.exists():
            clips.append(clip)
        else:
            clip = None
        deck.add_note(
            to_genanki_note(
                item, prod_model, bidir_model, cloze_model, position, clip.name if clip else None
            )
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    package = genanki.Package(deck, media_files=[str(clip) for clip in clips])
    package.write_to_file(str(output_path))

    stats = compute_stats(interleaved) | {"notes_with_audio": len(clips)}
    if stats_path is not None:
        stats_path.parent.mkdir(parents=True, exist_ok=True)
        stats_path.write_text(
            json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-audio",
        action="store_true",
        help="fail unless every note has its audio clip (used for releases)",
    )
    require_audio = parser.parse_args().require_audio
    try:
        stats = build_deck(audio_dir=AUDIO_DIR)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(
        f"Built {DEFAULT_OUTPUT} successfully: "
        f"{stats['total_notes']} notes, {stats['total_cards']} cards, "
        f"{stats['notes_with_audio']} notes with audio."
    )
    if require_audio and stats["notes_with_audio"] < stats["total_notes"]:
        print("Some notes have no audio clip; see scripts/audio.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
