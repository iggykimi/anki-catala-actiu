"""Speak the Catalan sentence of each note with Piper and the 'upc_ona' voice.

Clips live in .cache/audio/ and never enter git. The usual flow is:

    uv run --group audio python scripts/audio.py synthesize   # make the missing clips
    uv run python scripts/audio.py pack                       # zip them for a GitHub release
    uv run python scripts/audio.py fetch                      # get the zip a release build uses

Synthesis is random, so two runs never give the same audio. Release builds therefore use the
published zip, whose clips can be listened to beforehand, instead of synthesizing again.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.validate import LoadedNote, load_and_validate

AUDIO_DIR = ROOT_DIR / ".cache" / "audio"
VOICE_DIR = ROOT_DIR / ".cache" / "piper"
PACK_PATH = ROOT_DIR / "dist" / "catala-actiu-audio.zip"

# Reviewed clips, published as an asset of their own release. Update both when repacking.
PACK_URL = (
    "https://github.com/iggykimi/anki-catala-actiu/releases/download/audio-1/catala-actiu-audio.zip"
)
PACK_SHA256 = "7663965ba14bf3b7824d59b72a7131ada1d4ee33f129b94ec4d8538a5151aef8"

# Voice files at a fixed commit of the official repository. See LICENSE for their licences.
VOICE_URL = (
    "https://huggingface.co/rhasspy/piper-voices/resolve/"
    "8d2c956a41f53fda9e69322732b123196795ab29/ca/ca_ES/upc_ona/medium/"
)
VOICE_FILES = {
    "ca_ES-upc_ona-medium.onnx": (
        "d210b23fe4752d116136c34c47fe4777ddb78d79dd5076a50a483034d5df0e1d"
    ),
    "ca_ES-upc_ona-medium.onnx.json": (
        "b3c310d1a0dacf092ffdf3f2fd7b797ce18d33ebe70e34cf9033a91c9053741d"
    ),
}

THREADS = 2
BIT_RATE_KBPS = 40
PAUSE_SECONDS = 0.25  # between the sentences of one clip
VOLUME = 0.9  # leaves room for the peaks that MP3 encoding adds

# Words whose consonants, diphthong or stress espeak-ng gets wrong, as Central Catalan phonemes.
# Open and closed vowels are left alone: the voice was trained on espeak-ng's own labels.
PRONUNCIATIONS = {
    "l'aeroport": "ləeɾupˈɔrt",
    "correcuita": "kurəkˈujtə",
    "fruita": "fɾˈujtə",
    "pizza": "pˈitsə",
    "pizzeria": "pitsəɾˈiə",
    "plantar": "pləntˈa",
    "rauxa": "rˈawʃə",
    "reeixiràs": "rəəʃiɾˈas",
    "s'afaita": "səfˈajtə",
    "truita": "tɾˈujtə",
    "xiuxiuejar": "ʃiwʃiwəʒˈa",
}
_PRONUNCIATION_PATTERN = re.compile(
    r"(?<![\w'-])("
    + "|".join(sorted(PRONUNCIATIONS, key=len, reverse=True))
    + r")(?![\w-])([.,;:!?]?)",
    re.IGNORECASE,
)


def spoken_text(raw: dict[str, Any]) -> str:
    """Return the full sentence to speak, with '[[phonemes]]' for the words in PRONUNCIATIONS.

    Punctuation goes inside the brackets: Piper drops a full stop left alone after them.
    """
    sentence = (raw.get("full_ca") or raw["example_ca"]).strip()
    return _PRONUNCIATION_PATTERN.sub(
        lambda match: f"[[{PRONUNCIATIONS[match[1].lower()]}{match[2]}]]", sentence
    )


def clip_name(note: LoadedNote) -> str:
    """Name a clip after its note and content, so that Anki never keeps an outdated file."""
    digest = hashlib.sha256(f"upc_ona-medium|{spoken_text(note.raw)}".encode()).hexdigest()
    return f"catala-actiu_{note.id}_{digest[:10]}.mp3"


def download(url: str, sha256: str, path: Path) -> Path:
    """Return path, downloading it first when it is missing or has another checksum."""
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == sha256:
        return path
    with urllib.request.urlopen(url, timeout=120) as response:
        content = response.read()
    if hashlib.sha256(content).hexdigest() != sha256:
        raise ValueError(f"unexpected SHA-256 for {url}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def synthesize(notes: list[LoadedNote], audio_dir: Path = AUDIO_DIR) -> int:
    """Make the missing clips and return how many were made. It can be stopped and resumed."""
    import lameenc
    import numpy as np
    import onnxruntime
    from piper import PiperVoice, SynthesisConfig
    from piper.config import PiperConfig

    missing = [note for note in notes if not (audio_dir / clip_name(note)).exists()]
    if not missing:
        return 0

    model, config = (
        download(VOICE_URL + name, sha256, VOICE_DIR / name) for name, sha256 in VOICE_FILES.items()
    )
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = THREADS
    options.inter_op_num_threads = 1
    voice = PiperVoice(
        config=PiperConfig.from_dict(json.loads(config.read_text(encoding="utf-8"))),
        session=onnxruntime.InferenceSession(
            str(model), sess_options=options, providers=["CPUExecutionProvider"]
        ),
    )
    settings = SynthesisConfig(volume=VOLUME)

    audio_dir.mkdir(parents=True, exist_ok=True)
    for done, note in enumerate(missing, start=1):
        pieces: list[np.ndarray] = []
        for chunk in voice.synthesize(spoken_text(note.raw), settings):
            if pieces:
                pieces.append(np.zeros(int(chunk.sample_rate * PAUSE_SECONDS), dtype=np.int16))
            pieces.append(chunk.audio_int16_array)

        encoder = lameenc.Encoder()
        encoder.set_bit_rate(BIT_RATE_KBPS)
        encoder.set_in_sample_rate(voice.config.sample_rate)
        encoder.set_channels(1)
        encoder.set_quality(2)
        encoder.silence()
        mp3 = encoder.encode(np.concatenate(pieces).tobytes()) + encoder.flush()

        path = audio_dir / clip_name(note)
        partial = path.with_suffix(".part")
        partial.write_bytes(mp3)
        partial.replace(path)
        if done % 50 == 0 or done == len(missing):
            print(f"{done}/{len(missing)} clips", flush=True)
    return len(missing)


def pack(notes: list[LoadedNote], audio_dir: Path = AUDIO_DIR, pack_path: Path = PACK_PATH) -> str:
    """Zip the clips of the current notes and return the SHA-256 for PACK_SHA256."""
    pack_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(pack_path, "w") as archive:
        for name in sorted(clip_name(note) for note in notes):
            # A fixed date makes the same clips always give the same zip.
            archive.writestr(zipfile.ZipInfo(name), (audio_dir / name).read_bytes())
    return hashlib.sha256(pack_path.read_bytes()).hexdigest()


def fetch(audio_dir: Path = AUDIO_DIR, pack_path: Path = PACK_PATH) -> None:
    """Download the published clips, check them and unpack them."""
    download(PACK_URL, PACK_SHA256, pack_path)
    audio_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(pack_path) as archive:
        archive.extractall(audio_dir)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["synthesize", "pack", "fetch"])
    command = parser.parse_args().command
    if command == "fetch":
        fetch()
        return 0

    notes, errors = load_and_validate()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if command == "synthesize":
        print(f"{synthesize(notes)} new clips in {AUDIO_DIR}")
    else:
        print(f"{PACK_PATH}\nPACK_SHA256 = {pack(notes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
