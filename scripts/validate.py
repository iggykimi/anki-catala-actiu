"""Structure, orthography and card-front checks for Català Actiu YAML data."""

from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.lexicon import (
    FUNCTION_WORDS,
    DictionaryUnavailableError,
    ensure_dictionary,
    example_uses_answer,
    find_unknown_words,
    load_lemmas,
    tokenize,
)

TEMPLATES_DIR = ROOT_DIR / "templates"
DATA_DIR = ROOT_DIR / "data"

VALID_KINDS = {"prod", "bidir", "cloze"}
VALID_TIERS = {1, 2, 3}
ID_PATTERN = re.compile(r"^[a-z0-9_-]+$")
CLOZE_C1_PATTERN = re.compile(r"\{\{c1::(.*?)(?:::(.*?))?\}\}")
CLOZE_OTHER_PATTERN = re.compile(r"\{\{c(?:[2-9]|\d{2,})::")
TEMPLATE_FIELD_PATTERN = re.compile(r"\{\{(?:[#^/]|cloze:)?(\w+)\}\}")
SPANISH_ARTICLE_PATTERN = re.compile(r"(el|los|la|las) ")
GENDER_CLUE_PATTERN = re.compile(r"\b(?:masculin|femenin|género)", re.IGNORECASE)
PARENTHESIS_PATTERN = re.compile(r"\((.*?)\)")
SINGLE_GENDER_PATTERN = re.compile(r"nom \(([mf])\.(?: pl\.)?\)")

VALID_TAGS = """
    tema::casa tema::menjar tema::ciutat tema::feina tema::temps tema::cos tema::emocions
    tema::verbs tema::connectors tema::falsos_amics tema::coloquial
    gram::verbs gram::present gram::imperfet gram::passat_perifrastic gram::perfet gram::futur
    gram::condicional gram::subjuntiu gram::imperatiu gram::incoatius
    gram::pronoms_febles gram::en gram::hi gram::ho gram::relatius gram::articles
    gram::preposicions gram::ser_estar gram::hores gram::diacritics gram::ortografia
    gram::perifrasis gram::plusquamperfet gram::numerals gram::connectors
    opaca cognat genere trampa castellanisme coloquial salutacio
""".split()  # noqa: SIM905 - a one-item-per-line list is unreadable

# Diacritics abolished in the 2016 IEC orthography reform, from the style guide of the
# Universitat de Barcelona (https://www.ub.edu/llibre-estil/criteri.php?id=3265).
# The dictionary used by scripts/lexicon.py still lists both spellings, so it cannot replace this.
# The 15 official kept diacritics are:
# bé, déu, és, mà, més, món, pèl, què, sé, sí, sòl, són, té, ús, vós.
ABOLISHED_DIACRITICS = """
    adéu adéus adéu-siau almón bóta bótes cóc cócs cóm cóms cóp cóps cós cóssos dóna dónes
    entresòl entresòls grata-sòl grata-sòls litosòl litosòls mol·lisòl mol·lisòls paleosòl
    paleosòls regosòl regosòls ressòl ressòls subsòl subsòls vertisòl vertisòls
    féu contraféu desféu estraféu perféu reféu satisféu fóra jóc jócs marededéu marededéus
    mèu mèus gatamèus mòlt mòlta mòlts mòltes remòlt remòlta remòlts remòltes móra móres
    nét néta néts nétes besnét besnéta besnéts besnétes quadrinét quadrinéta quadrinéts
    quadrinétes rebesnét rebesnéta rebesnéts rebesnétes renét renéta renéts renétes
    nós nòs ós óssa óssos ósses pórca pórques pregadéu pregadéus redéu repèl repèls contrapèl
    empèl rés rodamón rodamóns ròssa ròsses séc sécs sègle sègles semidéu semidéus sèu sèus séu
    sóc só submón submóns tòt tòts véna vénes vénda véndes véns vénen revéns revénen vés
    véu benvéu entrevéu malvéu prevéu
""".split()  # noqa: SIM905 - a one-item-per-line list is unreadable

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


def front_fields(template: str) -> set[str]:
    """Return the note fields that a front template shows."""
    return set(TEMPLATE_FIELD_PATTERN.findall(template))


def cloze_front_reveals_answer(raw: dict[str, Any], template: str) -> bool:
    """Tell whether the hint, or the topic when the front shows it, contains the answer."""
    match = CLOZE_C1_PATTERN.search(raw["cloze_ca"])
    answer, hint = match[1].strip("' "), match[2] or ""
    shown = [hint]
    if "GrammarTopic" in front_fields(template):
        shown.append(raw["grammar_topic"])
    pattern = re.compile(rf"(?<!\w){re.escape(answer)}(?!\w)", re.IGNORECASE)
    return any(pattern.search(text) for text in shown)


def answer_words_in_clues(raw: dict[str, Any]) -> list[str]:
    """Return the answer's words given away by the hint or by a parenthesis in the prompt.

    Words shared with the Spanish prompt itself, as in 'la manta', are not counted.
    """
    clues = " ".join([str(raw.get("hint", "")), *PARENTHESIS_PATTERN.findall(raw["es"])])
    prompt = PARENTHESIS_PATTERN.sub("", raw["es"])
    given_away = set(tokenize(raw["ca"])) & set(tokenize(clues))
    return sorted(given_away - FUNCTION_WORDS - set(tokenize(prompt)))


def gender_differs_from_spanish(raw: dict[str, Any]) -> bool:
    """Tell whether a noun has one gender in Catalan and the other one in Spanish."""
    catalan = SINGLE_GENDER_PATTERN.fullmatch(raw["pos"])
    spanish = SPANISH_ARTICLE_PATTERN.match(raw["es"])
    if not catalan or not spanish:
        return False
    return catalan[1] != ("m" if spanish[1] in {"el", "los"} else "f")


def check_fronts_and_tags(notes: list[LoadedNote], cloze_front: str, prod_front: str) -> list[str]:
    """Check that card fronts do not give the answer away and that tags are consistent."""
    errors: list[str] = []
    if "POS" in front_fields(prod_front):
        errors.append("prod_front.html: showing 'POS' before answering reveals the noun's gender")
    for note in notes:
        unknown_tags = sorted(set(note.raw["tags"]) - set(VALID_TAGS))
        if unknown_tags:
            errors.append(f"{note.id}: unknown tag(s) {unknown_tags}; see VALID_TAGS")
        if note.kind == "cloze":
            if cloze_front_reveals_answer(note.raw, cloze_front):
                errors.append(f"{note.id}: the front of the card shows the answer")
            continue
        given_away = answer_words_in_clues(note.raw)
        if given_away:
            errors.append(f"{note.id}: the hint or the prompt gives away {given_away}")
        if GENDER_CLUE_PATTERN.search(f"{note.raw['es']} {note.raw.get('hint', '')}"):
            errors.append(f"{note.id}: the hint or the prompt tells the gender")
        if "cognat" in note.raw["tags"] and note.tier != 3:
            errors.append(f"{note.id}: a transparent cognate ('cognat') must be in tier 3")
        if gender_differs_from_spanish(note.raw) and "genere" not in note.raw["tags"]:
            errors.append(f"{note.id}: gender differs from Spanish, tag 'genere' is missing")
    return errors


def check_language(notes: list[LoadedNote], dictionary: Path) -> list[str]:
    """Check spelling and that each vocabulary example uses the word it illustrates."""
    texts = [
        (note, field, note.raw[field])
        for note in notes
        for field in ("ca", "example_ca", "full_ca")
        if isinstance(note.raw.get(field), str)
    ]
    lemmas = load_lemmas({word for *_, text in texts for word in tokenize(text)}, dictionary)

    errors = []
    for note, field, text in texts:
        unknown = find_unknown_words(text, lemmas)
        if unknown:
            errors.append(f"{note.id}: unknown word(s) {unknown} in '{field}': {text!r}")
        answer = str(note.raw.get("ca", ""))
        if field == "example_ca" and not example_uses_answer(answer, text, lemmas):
            errors.append(f"{note.id}: example does not use {answer!r}: {text!r}")
    return errors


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

    if not errors:
        errors = check_fronts_and_tags(
            notes,
            cloze_front=(TEMPLATES_DIR / "cloze_front.html").read_text(encoding="utf-8"),
            prod_front=(TEMPLATES_DIR / "prod_front.html").read_text(encoding="utf-8"),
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
    try:
        errors += check_language(notes, ensure_dictionary())
    except DictionaryUnavailableError as exc:
        errors.append(str(exc))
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
