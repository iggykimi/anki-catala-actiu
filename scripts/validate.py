"""Validation and IEC post-2016 linter for Català Actiu YAML data."""

from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

VALID_KINDS = {"prod", "bidir", "cloze"}
VALID_TIERS = {1, 2, 3}
ID_PATTERN = re.compile(r"^[a-z0-9_-]+$")
CLOZE_C1_PATTERN = re.compile(r"\{\{c1::(.*?)(?:::(.*?))?\}\}")
CLOZE_OTHER_PATTERN = re.compile(r"\{\{c(?:[2-9]|\d{2,})::")

# Diacritics abolished in the 2016 IEC orthography reform.
# The 15 official kept diacritics are: bé, déu, és, mà, més, món, pèl, què, sé, sí, sòl, són, té, ús, vós.
ABOLISHED_DIACRITICS = [
    "sóc",
    "dóna",
    "dónes",
    "fóra",
    "véns",
    "vénen",
    "móra",
    "móres",
    "nét",
    "néta",
    "néts",
    "nétes",
    "ós",
    "óssa",
    "óssos",
    "ósses",
    "bóta",
    "bótes",
    "véna",
    "vénes",
    "jóc",
    "mòlt",
    "mòlta",
    "mòlts",
    "mòltes",
    "séu",
    "vés",
    "féu",
    "cós",
]

IEC_2016_REGEX = re.compile(
    r"(?<!\w)(" + "|".join(re.escape(w) for w in ABOLISHED_DIACRITICS) + r")(?!\w)",
    re.IGNORECASE,
)


@dataclass
class LoadedNote:
    """Normalized representation of a validated YAML note."""

    id: str
    module: str
    module_title: str
    kind: str
    tier: int
    raw: dict[str, Any]

    @property
    def card_count(self) -> int:
        return 2 if self.kind == "bidir" else 1


def find_iec_2016_violations(text: str) -> list[str]:
    """Return any abolished pre-2016 Catalan diacritics found in text."""
    return IEC_2016_REGEX.findall(text)


def expand_cloze(cloze_text: str) -> str:
    """Expand {{c1::answer::hint}} or {{c1::answer}} to plain answer text."""
    return CLOZE_C1_PATTERN.sub(r"\1", cloze_text)


def load_and_validate(data_dir: Path = DATA_DIR) -> tuple[list[LoadedNote], list[str]]:
    """Load all YAML files in data_dir and return (notes, errors)."""
    errors: list[str] = []
    notes: list[LoadedNote] = []

    if not data_dir.exists():
        return [], [f"Data directory not found: {data_dir}"]

    yaml_files = sorted(data_dir.glob("*.yaml"))
    if not yaml_files:
        return [], [f"No YAML files found in {data_dir}"]

    seen_ids: set[str] = set()
    seen_ca: dict[str, str] = {}
    seen_sentences: dict[str, str] = {}

    for path in yaml_files:
        try:
            payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"{path.name}: invalid YAML ({exc})")
            continue

        if not isinstance(payload, dict):
            errors.append(f"{path.name}: root must be a YAML mapping")
            continue

        module = payload.get("module")
        title = payload.get("title")
        raw_notes = payload.get("notes")

        if not isinstance(module, str) or not module.strip():
            errors.append(f"{path.name}: missing or empty 'module'")
            continue
        if not isinstance(title, str) or not title.strip():
            errors.append(f"{path.name}: missing or empty 'title'")
            continue
        if not isinstance(raw_notes, list) or not raw_notes:
            errors.append(f"{path.name}: 'notes' must be a non-empty list")
            continue

        for idx, item in enumerate(raw_notes, start=1):
            ctx = f"{path.name}#{idx}"
            if not isinstance(item, dict):
                errors.append(f"{ctx}: note must be a mapping")
                continue

            note_id = item.get("id")
            if not isinstance(note_id, str) or not ID_PATTERN.match(note_id):
                errors.append(f"{ctx}: invalid or missing 'id' ({note_id!r})")
                continue
            ctx = f"{path.name}:{note_id}"

            if note_id in seen_ids:
                errors.append(f"{ctx}: duplicate note id '{note_id}'")
                continue
            seen_ids.add(note_id)

            kind = item.get("kind")
            if kind not in VALID_KINDS:
                errors.append(
                    f"{ctx}: invalid kind {kind!r}; expected one of {sorted(VALID_KINDS)}"
                )
                continue

            tier = item.get("tier")
            if tier not in VALID_TIERS:
                errors.append(f"{ctx}: invalid tier {tier!r}; expected 1, 2, or 3")

            tags = item.get("tags")
            if (
                not isinstance(tags, list)
                or not tags
                or any(not isinstance(t, str) or not t.strip() or " " in t for t in tags)
            ):
                errors.append(f"{ctx}: 'tags' must be a non-empty list of space-free strings")

            ca_fields_to_lint: list[str] = []

            if kind in {"prod", "bidir"}:
                for req in ("ca", "es", "pos", "example_ca", "example_es"):
                    val = item.get(req)
                    if not isinstance(val, str) or not val.strip():
                        errors.append(f"{ctx}: missing or empty '{req}'")

                ca_val = str(item.get("ca", "")).strip()
                ex_ca = str(item.get("example_ca", "")).strip()
                ca_fields_to_lint.extend([ca_val, ex_ca, str(item.get("note", ""))])

                ca_norm = ca_val.lower()
                if ca_norm and not item.get("homograph", False):
                    if ca_norm in seen_ca:
                        errors.append(
                            f"{ctx}: duplicate 'ca' {ca_val!r} (already in {seen_ca[ca_norm]})"
                        )
                    else:
                        seen_ca[ca_norm] = note_id

                ex_norm = ex_ca.lower()
                if ex_norm:
                    if ex_norm in seen_sentences:
                        errors.append(
                            f"{ctx}: duplicate 'example_ca' {ex_ca!r} (already in {seen_sentences[ex_norm]})"
                        )
                    else:
                        seen_sentences[ex_norm] = note_id

            elif kind == "cloze":
                for req in ("cloze_ca", "full_ca", "es", "grammar_topic"):
                    val = item.get(req)
                    if not isinstance(val, str) or not val.strip():
                        errors.append(f"{ctx}: missing or empty '{req}'")

                cloze_ca = str(item.get("cloze_ca", "")).strip()
                full_ca = str(item.get("full_ca", "")).strip()
                ca_fields_to_lint.extend([cloze_ca, full_ca, str(item.get("note", ""))])

                c1_matches = CLOZE_C1_PATTERN.findall(cloze_ca)
                other_matches = CLOZE_OTHER_PATTERN.findall(cloze_ca)
                if len(c1_matches) != 1 or other_matches:
                    errors.append(
                        f"{ctx}: cloze_ca must contain exactly one {{{{c1::...}}}} deletion (Wozniak atomicity)"
                    )
                elif expand_cloze(cloze_ca) != full_ca:
                    errors.append(
                        f"{ctx}: expanded cloze_ca ({expand_cloze(cloze_ca)!r}) != full_ca ({full_ca!r})"
                    )

                full_norm = full_ca.lower()
                if full_norm:
                    if full_norm in seen_sentences:
                        errors.append(
                            f"{ctx}: duplicate 'full_ca' {full_ca!r} (already in {seen_sentences[full_norm]})"
                        )
                    else:
                        seen_sentences[full_norm] = note_id

            for text in ca_fields_to_lint:
                if not text:
                    continue
                violations = find_iec_2016_violations(text)
                if violations:
                    errors.append(
                        f"{ctx}: pre-2016 IEC diacritic(s) found {violations} in {text!r}"
                    )

            notes.append(
                LoadedNote(
                    id=note_id,
                    module=module.strip(),
                    module_title=title.strip(),
                    kind=kind,
                    tier=int(tier) if isinstance(tier, int) else 1,
                    raw=item,
                )
            )

    return notes, errors


def compute_stats(notes: list[LoadedNote]) -> dict[str, Any]:
    """Compute deck summary statistics from validated notes."""
    by_module: dict[str, dict[str, Any]] = {}
    by_kind = Counter()
    by_tier = Counter()
    total_cards = 0

    for note in notes:
        total_cards += note.card_count
        by_kind[note.kind] += 1
        by_tier[str(note.tier)] += 1
        mod_entry = by_module.setdefault(
            note.module,
            {"title": note.module_title, "notes": 0, "cards": 0},
        )
        mod_entry["notes"] += 1
        mod_entry["cards"] += note.card_count

    return {
        "total_notes": len(notes),
        "total_cards": total_cards,
        "by_kind": dict(sorted(by_kind.items())),
        "by_tier": dict(sorted(by_tier.items())),
        "by_module": by_module,
    }


def main() -> int:
    notes, errors = load_and_validate()
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    stats = compute_stats(notes)
    print(
        f"Validation OK: {stats['total_notes']} notes, "
        f"{stats['total_cards']} cards across {len(stats['by_module'])} modules."
    )
    print(f"By kind: {stats['by_kind']}")
    print(f"By tier: {stats['by_tier']}")
    for slug, info in stats["by_module"].items():
        print(
            f"  - {slug:38s} | {info['notes']:3d} notes | {info['cards']:3d} cards | {info['title']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
