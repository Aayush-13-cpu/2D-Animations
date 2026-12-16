"""Score and sound effects for a built manifest, synthesised here (no samples, nothing to license).

python engine/sound.py <video_id> [seconds]   -> music.wav, sfx.wav (44.1 kHz mono) in the working directory

music  one cue per chapter: its mood comes from the feelings acted in it (calm / sad / tense / triumph), its colour
       from the genre (gospel: warm pad + harp; zen: drone + sparse bells, no beat; lore: dark pad, bass pulse, drum)
sfx    on the frames things happen: footsteps on walks, a whoosh on flights and chapter changes, a pop when a prop
       appears, a tick on a name label, an impact under a comic sound-effect word, rain and thunder with the weather,
       a riser + pop when an explainer graphic comes in
Workflow 2 ducks the music under the voice, adds the effects and loudness-normalises the mix.
"""
from __future__ import annotations

import json
import re
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 44100
MOOD = {"sad": {"sad", "grief", "despair", "shame", "weary"},
        "tense": {"angry", "rage", "fear", "shocked", "worried", "determined", "cunning", "contempt", "menace", "surprise"},
        "triumph": {"joy", "happy", "hope", "awe", "pride"}}  # everything else: calm
# per genre: root (Hz) and scale steps; per mood: a progression (scale degrees) and tempo (bpm)
KEYS = {"gospel": (146.83, [0, 2, 4, 5, 7, 9, 11]), "lore": (164.81, [0, 2, 3, 5, 7, 8, 10]), "zen": (130.81, [0, 2, 4, 7, 9])}
PROG = {"calm": ([0, 5, 3, 4], 72), "sad": ([5, 3, 0, 4], 66), "tense": ([0, 0, 1, 0], 92), "triumph": ([0, 4, 5, 3], 96)}


def tone(freq: float, dur: float, harm=(1, .5, .25, .12), decay: float = 0.0, attack: float = 0.01, detune: float = 0.0) -> np.ndarray:
    """Additive tone: harmonics with falling level; decay > 0 makes a pluck/bell (high partials die first)."""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for k, a in enumerate(harm, 1):
        env = np.exp(-t * decay * (1 + 0.6 * k)) if decay else 1.0
        out += a * env * np.sin(2 * np.pi * freq * k * t)
        if detune:
            out += a * env * np.sin(2 * np.pi * freq * k * (1 + detune) * t)
    env = np.minimum(1, t / max(attack, 1e-3))
    rel = min(len(t), int(0.25 * SR))
    if rel:
        env[-rel:] *= np.linspace(1, 0, rel)
    return out * env


def noise(dur: float, seed: int, colour: float = 0.0) -> np.ndarray:  # colour 0 white .. 0.995 dark (lowpass via FFT)
    n = int(dur * SR)
    x = np.random.default_rng(seed).standard_normal(n)
    if colour:
        f = np.fft.rfftfreq(n, 1 / SR)
        x = np.fft.irfft(np.fft.rfft(x) / (1 + f / (SR * (1 - colour) / 40)), n)
    return x / (np.abs(x).max() + 1e-9)


def add(buf: np.ndarray, at: float, x: np.ndarray, gain: float) -> None:
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    x, i = x[max(0, -i):], max(0, i)
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += gain * x[:n]


def room(x: np.ndarray, wet: float = 0.35) -> np.ndarray:  # cheap reverb: a few spaced, fading echoes
    y = x.copy()
    for d, g in ((0.037, .5), (0.071, .4), (0.113, .32), (0.191, .25), (0.293, .18), (0.411, .12)):
        k = int(d * SR)
        y[k:] += wet * g * x[:-k]
    return y


def note(root: float, steps: list[int], degree: int, octave: int = 0) -> float:
    o, d = divmod(degree, len(steps))
    return root * 2 ** ((steps[d] + 12 * (o + octave)) / 12)


def chapters(m: dict) -> list[tuple[float, float, str]]:
    """(start s, end s, mood) per chapter; a chapter starts at a dip transition."""
    fps, out, cur = m["fps"], [], None
    for s in m["scenes"]:
        if cur is None or s.get("transition") == "dip":
            if cur:
                out.append(cur)
            cur = [s["start_frame"] / fps, s["end_frame"] / fps, []]
        cur[1] = s["end_frame"] / fps
        cur[2] += [b["expression"] for c in s["characters"] for b in c["beats"] if b.get("expression")]
    out.append(cur)

    def mood(emos):
        n = {k: sum(e in v for e in emos) for k, v in MOOD.items()}
        best = max(n, key=n.get)
        return best if n[best] >= max(3, 0.3 * len(emos)) else "calm"
    return [(a, b, mood(e)) for a, b, e in out]


def music(m: dict, dur: float) -> np.ndarray:
    theme = m["theme"]
    root, steps = KEYS[theme]
    buf = np.zeros(int(dur * SR) + SR)
    rng = np.random.default_rng(7)
    for a, b, mood in chapters(m):
        if a >= dur:
            break
        prog, bpm = PROG[mood]
        beat = 60 / (bpm * (0.7 if theme == "zen" else 1))
        bar, length = 4 * beat, min(b, dur) - a
        cue = np.zeros(int((length + 4) * SR))
        low = -1 if mood in ("sad", "tense") else 0
        t, k = 0.0, 0
        while t < length:
            deg = prog[k % len(prog)]
            chord = ([note(root, steps, deg + i, low) for i in (0, 2, 4)] if theme != "zen"
                     else [note(root, steps, deg, low), note(root, steps, deg + 3, low)])  # zen: open fourths, no third
            for f in chord:  # the pad: slow attack, detuned, soft
                add(cue, t, tone(f / 2, bar + 1.2, harm=(1, .35, .15), attack=1.2, detune=0.003), 0.05)
            if theme == "gospel" or (theme == "lore" and mood in ("calm", "sad")):  # harp arpeggio
                n = 8 if mood == "triumph" else 4
                for i in range(n):
                    add(cue, t + i * bar / n, tone(chord[i % len(chord)] * (2 if i % 4 >= 2 else 1), 2.5, harm=(1, .4, .2, .1), decay=2.2), 0.05)
            if theme == "zen":  # a bell now and then, from the pentatonic scale
                for i in range(4):
                    if rng.random() < 0.45:
                        add(cue, t + i * beat + rng.random() * 0.2,
                            tone(note(root, steps, int(rng.integers(5, 12))), 4, harm=(1, .3, .55, .1), decay=0.9), 0.045)
            if theme == "lore" or mood in ("tense", "triumph"):  # pulse: bass on every beat, a drum on 1 and 3
                for i in range(4):
                    add(cue, t + i * beat, tone(note(root, steps, deg, -2), beat * 0.9, harm=(1, .3), decay=3), 0.07)
                    if theme == "lore" and i % 2 == 0 and mood != "calm":
                        tt = np.arange(int(0.4 * SR)) / SR
                        add(cue, t + i * beat, np.sin(2 * np.pi * (45 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9), 0.12)
            t += bar
            k += 1
        cue = room(cue, 0.45)
        env = np.ones(len(cue))
        fi, fo, end = int(2.5 * SR), int(3.0 * SR), int(length * SR)
        env[:fi] = np.linspace(0, 1, fi)
        env[end:] = 0
        env[max(0, end - fo):end] *= np.linspace(1, 0, min(fo, end))
        add(buf, a, cue * env, 1.0)
    return buf[:int(dur * SR)]


def sfx(m: dict, dur: float) -> np.ndarray:
    fps, buf = m["fps"], np.zeros(int(dur * SR) + SR)
    tt = lambda d: np.arange(int(d * SR)) / SR
    whoosh = noise(0.7, 1, 0.9) * np.sin(np.pi * tt(0.7) / 0.7) ** 2
    pop = np.sin(2 * np.pi * (500 + 900 * np.exp(-tt(0.12) * 40)) * tt(0.12)) * np.exp(-tt(0.12) * 30)
    tick = np.sin(2 * np.pi * 1800 * tt(0.05)) * np.exp(-tt(0.05) * 90)
    step = noise(0.08, 2, 0.97) * np.exp(-tt(0.08) * 60)
    t9 = tt(0.9)
    impact = np.sin(2 * np.pi * (40 + 90 * np.exp(-t9 * 12)) * t9) * np.exp(-t9 * 5) + 0.5 * noise(0.9, 3, 0.8) * np.exp(-t9 * 9)
    riser = noise(0.6, 4, 0.6) * np.linspace(0, 1, int(0.6 * SR)) ** 2
    thunder = noise(3.0, 5, 0.995) * np.exp(-tt(3.0) * 1.2) * (1 - np.exp(-tt(3.0) * 20))
    rain = noise(6.0, 6, 0.5) * np.sin(np.pi * tt(6.0) / 6.0)
    chime = tone(1174.66, 3, harm=(1, .2, .4), decay=1.2) + tone(1567.98, 3, harm=(1, .2, .3), decay=1.4)
    def call(hz: float, slide: float, d: float) -> np.ndarray:  # one note of a human whistle: a breathy sine that slides into pitch
        x = tt(d)
        f = hz * (1 - slide * np.exp(-x * 22)) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * x))
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.05 * noise(d, 8, 0.4)) * np.minimum(1, x / 0.03) * np.minimum(1, (d - x) / 0.09)
    whistle = np.zeros(int(1.2 * SR))
    for at, note_ in ((0.0, call(1318.5, 0.08, 0.36)), (0.43, call(1760.0, 0.05, 0.6))):
        whistle[int(at * SR):int(at * SR) + len(note_)] += note_[:len(whistle) - int(at * SR)]
    for s in m["scenes"]:
        s0, s1 = s["start_frame"] / fps, s["end_frame"] / fps
        if s0 >= dur:
            break
        if s.get("transition") == "dip":
            add(buf, s0 - 0.3, whoosh, 0.25)
            if m["theme"] != "lore":
                add(buf, s0 + 0.2, chime, 0.08)
        if "rain" in s.get("fx", []) or s.get("sky") == "storm":
            for k in range(int((s1 - s0) / 3) + 1):  # overlapping 6 s swells: a steady bed
                add(buf, s0 + 3 * k, rain, 0.05)
        if "lightning" in s.get("fx", []):
            for k in range(int((s1 - s0 - 0.6) / 9.9) + 1):  # stage flashes every 3.3 s from 0.6 s: thunder on every third
                add(buf, s0 + 0.85 + 9.9 * k, thunder, 0.35)
        for c in s["characters"]:
            if c["asset"].startswith("crowd"):
                continue
            for b in c["beats"]:
                g, f = b.get("gait"), b["frame"] / fps
                if g in ("walk", "run"):
                    every = 0.32 if g == "walk" else 0.2
                    for k in range(int((b.get("ease") or 0) / fps / every)):
                        add(buf, f + k * every, step, 0.05 if g == "walk" else 0.07)
                elif g == "fly":
                    add(buf, f, whoosh, 0.3)
        for p in s["props"]:
            if p.get("enter_frame") and p["asset"] == "impact":  # a blow or an explosion
                add(buf, p["enter_frame"] / fps, impact, 0.35)
            elif p.get("enter_frame") and p.get("animation") in ("pop", "slam", "fade"):
                add(buf, p["enter_frame"] / fps, pop, 0.12)
        for t in s["text"]:
            f = t["enter_frame"] / fps
            if t["style"] == "label":
                add(buf, f, tick, 0.1)
            elif t["style"] == "sfx":  # a rushing word is a whoosh; anything else is a hit
                add(buf, f, *((whoosh, 0.4) if re.match(r"(WH|SW|FW|ZO|ZI|VR)", t["text"], re.I) else (impact, 0.45)))
            elif t["style"] == "graphic" and t.get("graphic") == "subscribe":  # the cursor clicks at 42 frames, the bell rings
                add(buf, f + 42 / fps, tick, 0.25)
                add(buf, f + 44 / fps, chime, 0.12)
            elif t["style"] == "graphic" and t.get("graphic") in ("pause", "end"):
                add(buf, f, chime, 0.1)
            elif t.get("graphic") == "whistle":
                add(buf, f, whistle, 0.16)
            elif t.get("graphic") == "sing":
                pass  # (the narrator tells it; the notes are only seen)
            elif t.get("graphic") == "stamp":
                add(buf, f + 4 / fps, impact, 0.4)
            elif t.get("graphic") in ("headline", "route"):
                add(buf, f, whoosh, 0.35)
                add(buf, f + 14 / fps, pop, 0.12)
            elif t.get("graphic") == "carve":  # the chisel
                for k in range(9):
                    add(buf, f + (10 + 6 * k) / fps, tick, 0.16)
            elif t.get("graphic") in ("many", "list"):
                for g in t.get("marks") or [t["enter_frame"] + 4 + 5 * k for k in range(7)]:
                    add(buf, g / fps, pop, 0.14)
            elif t["style"] == "graphic":
                add(buf, f - 0.6, riser, 0.06)
                add(buf, f, pop, 0.12)
    return buf[:int(dur * SR)]


def write(path: str, x: np.ndarray) -> None:
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    m = json.loads((next(ROOT.glob(f"*/videos/{sys.argv[1]}")) / "manifest.json").read_text(encoding="utf-8"))
    total = m["scenes"][-1]["end_frame"] / m["fps"]
    dur = min(total, float(sys.argv[2])) if len(sys.argv) == 3 else total
    write("music.wav", music(m, dur))
    write("sfx.wav", sfx(m, dur))
    print(f"music.wav, sfx.wav: {dur:.1f} s; chapter moods {[c[2] for c in chapters(m)]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
