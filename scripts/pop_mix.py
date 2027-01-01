#!/usr/bin/env python3
"""Mixes the sound of one chapter of the basics video: narration, sound effects and the music bed.

Usage: python scripts/pop_mix.py ch01     (scripts/basics.mts writes out/basics/parts/ch01.json; the result is ch01.wav)

plan.json: {"samples": n, "scenes": [{"chapter", "id", "at", "quiet"}], "events": [{"name", "at", "gain"}]}
Times are in samples at 48000 Hz. The length of the result is exactly `samples`, so the chapters can be joined.
"""

from __future__ import annotations

import json
import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "out" / "basics" / "parts"
RATE = 48000
MUSIC_UNDER_VOICE, MUSIC_ALONE = 0.05, 0.16
# Same levels as src/audio/sfx-levels.ts.
LEVEL = {"claw-click": 0.9, "thud": 0.9, "whoosh": 0.6, "key-tick": 0.5, "marker-swipe": 0.6, "ding": 0.8, "buzzer": 0.4,
         "pop": 0.8, "stamp": 0.9, "chime": 0.6, "rimshot": 0.8, "sting": 0.8}
EFFECTS = 0.4  # effects sit under the narrator


def load(path: Path) -> np.ndarray:
    """A 16-bit WAV file as mono 48 kHz samples."""
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2:
            sys.exit(f"{path}: expected a 16-bit WAV file")
        rate, channels = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, channels).mean(axis=1) / 32768
    if rate == RATE or not len(x):
        return x.astype(np.float32)
    # resample in the frequency domain, with silence at the end so that it does not wrap around
    n = (len(x) // rate + 2) * rate
    spectrum = np.fft.rfft(x, n)
    wide = np.zeros(n * RATE // rate // 2 + 1, complex)
    keep = min(len(spectrum), len(wide))
    wide[:keep] = spectrum[:keep]
    out = np.fft.irfft(wide, n * RATE // rate) * (RATE / rate)
    return out[: round(len(x) * RATE / rate)].astype(np.float32)


def add(mix: np.ndarray, sound: np.ndarray, at: int, gain: float = 1.0) -> None:
    end = min(len(mix), at + len(sound))
    if at < end:
        mix[at:end] += sound[: end - at] * gain


def envelope(voice: np.ndarray) -> np.ndarray:
    """1 where the narrator talks, 0 in the gaps, with soft edges of about a third of a second."""
    hop = RATE // 50
    n = len(voice) // hop + 1
    level = np.abs(np.pad(voice, (0, n * hop - len(voice)))).reshape(n, hop).max(axis=1)
    talk = (level > 0.02).astype(np.float32)
    talk = np.convolve(talk, np.ones(31), "same") > 0  # bridges the pauses between words
    soft = np.convolve(talk.astype(np.float32), np.ones(17) / 17, "same")
    return np.interp(np.arange(len(voice)), np.arange(n) * hop, soft).astype(np.float32)


def soften(x: np.ndarray, width: int = RATE // 2) -> np.ndarray:
    """Moving average, so that the music fades in and out."""
    total = np.cumsum(np.concatenate([np.zeros(1), np.pad(x, (width // 2, width - width // 2), "edge")]))
    return ((total[width:] - total[:-width]) / width)[: len(x)].astype(np.float32)


def main() -> None:
    wanted = sys.argv[1] if len(sys.argv) > 1 else ""
    plan_file = next((p for p in PARTS.glob("*.json") if p.stem == wanted), None)
    if plan_file is None:
        sys.exit(f"there is no plan for {wanted!r} in {PARTS}")
    plan = json.loads(plan_file.read_text(encoding="utf-8"))
    sound = lru_cache(None)(lambda name: load(ROOT / "audio" / "sfx" / f"{name}.wav"))
    voice = np.zeros(plan["samples"], np.float32)
    quiet = np.ones(plan["samples"], np.float32)
    for s in plan["scenes"]:
        add(voice, load(ROOT / "audio" / "voice" / f"basics-ep{int(s['chapter']):03d}" / f"scene{int(s['id'])}.wav"), s["at"])
        if s["quiet"]:  # no music while a bug is on the screen
            quiet[s["at"]: s["at"] + s["quiet"]] = 0
    bed = load(ROOT / "audio" / "music" / "bed-01.wav")
    music = np.resize(bed, plan["samples"])
    talk = envelope(voice)
    mix = voice + music * soften(quiet) * (MUSIC_ALONE + (MUSIC_UNDER_VOICE - MUSIC_ALONE) * talk)
    for e in plan["events"]:
        add(mix, sound(e["name"]), e["at"], LEVEL[e["name"]] * EFFECTS * e["gain"])
    mix *= 0.7  # room for the peaks; the last step sets the real loudness
    with wave.open(str(plan_file.with_suffix(".wav")), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    main()
