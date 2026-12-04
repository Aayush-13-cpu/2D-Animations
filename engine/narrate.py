"""Voice one video with Kokoro (CPU, Apache-2.0) and time it (runs on GitHub Actions, not locally).

python engine/narrate.py <video_id> [--voice am_michael] [--speed 0.95]

Reads videos/<id>/source.json (chapters -> beats -> "say", from a content repo) or videos/<id>/script.txt
(one beat per line). Writes videos/<id>/voice.wav (not committed), beats.json (when each beat is spoken, and who
voiced each quote) and timestamps.json (Whisper word timings).

Quoted speech is spoken in the character's own voice (VOICES). Who says a quote is decided by adapt.quote_speakers,
the same function the lip-sync uses, so the mouth that moves on screen is always the voice you hear.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

import adapt

ROOT = Path(__file__).resolve().parent.parent
SR = 24000  # Kokoro's output rate
GAP, GAP_CONT, PART_GAP, TAIL = 0.45, 0.2, 0.12, 1.0  # pause between beats / before a continuing sentence /
# between narration and a quote, hold at the very end (seconds)
# cast kind -> (Kokoro voice, speed) for its quoted lines; b*_ voices are British English
VOICES = {"jesus": ("bm_george", 0.92), "angel": ("bm_lewis", 0.9), "mary": ("af_heart", 0.95), "woman": ("af_bella", 0.97),
          "widow": ("bf_isabella", 0.92), "nun": ("bf_emma", 0.95), "dancer": ("af_bella", 1.0), "child": ("af_sky", 1.05),
          "man": ("am_adam", 0.97), "elder": ("bm_daniel", 0.9), "shepherd": ("am_eric", 0.97), "farmer": ("am_eric", 0.97),
          "master": ("bm_fable", 0.9), "monk": ("bm_daniel", 0.92), "seeker": ("am_liam", 1.0), "samurai": ("am_onyx", 0.92),
          "nasruddin": ("am_puck", 1.0), "rabbi": ("bm_daniel", 0.9), "jack": ("am_onyx", 0.85), "herojack": ("am_fenrir", 1.0),
          "jane": ("bf_emma", 1.0), "gent": ("bm_lewis", 0.95), "workman": ("am_eric", 1.0), "lady": ("bf_isabella", 0.97),
          "maid": ("bf_lily", 1.0), "constable": ("bm_daniel", 0.95), "soldier": ("am_fenrir", 0.95), "mayor": ("bm_george", 0.9),
          "duke": ("bm_fable", 0.88), "urchin": ("af_sky", 1.08), "townsman": ("am_adam", 0.95), "townswoman": ("af_bella", 0.95),
          "emperor": ("bm_george", 0.85), "householder": ("am_adam", 0.95), "servant": ("am_eric", 1.0), "king": ("bm_george", 0.9),
          "pharisee": ("bm_daniel", 0.9), "beggar": ("am_eric", 0.95), "blind": ("bm_daniel", 0.95),
          **{d: ("bm_george", 0.86) for d in adapt.DOOMS}, "doombot": ("am_onyx", 0.9), "victor": ("bm_lewis", 0.98),
          "reed": ("am_liam", 1.0), "sue": ("af_sarah", 1.0), "ben": ("am_echo", 0.95), "johnny": ("am_puck", 1.05),
          "cynthia": ("bf_isabella", 0.95), "werner": ("bm_daniel", 0.95), "mephisto": ("am_fenrir", 0.85), "strange": ("bm_lewis", 0.92)}
LEAD_CHAPTER, LEAD_SCRIPT = 1.6, 0.3  # silence before each chapter (holds its title card) / before a plain script


def load_chapters(vdir: Path) -> tuple[list[list[dict]], float]:
    """Beats grouped by chapter ({say, cast kinds, cont}), and the lead-in before each chapter."""
    src = vdir / "source.json"
    if src.exists():
        chapters = [[{"say": b["say"].strip(), "cast": [c["k"] for c in b.get("cast", []) + adapt.script_cast(b)], "cont": bool(b.get("cont"))}
                     for b in ch["beats"]] for ch in json.loads(src.read_text(encoding="utf-8"))["chapters"]]
        lead = LEAD_CHAPTER
    else:
        chapters = [[{"say": line.strip(), "cast": [], "cont": False}
                     for line in (vdir / "script.txt").read_text(encoding="utf-8").splitlines() if line.strip()]]
        lead = LEAD_SCRIPT
    if not any(chapters) or any(not b["say"] for ch in chapters for b in ch):
        raise SystemExit(f"{vdir}: empty narration")
    return chapters, lead


def parts(say: str, cast: list[str], carry: list[str], dialogue: dict | None = None) -> tuple[list[tuple[str, str | None]], list[str | None]]:
    """The beat as runs of (text, speaker kind or None = narrator), and the speaker of each quote in order
    (None when the narrator reads it: no character voice, e.g. the golem, which cannot speak)."""
    words = say.split()
    spans = adapt.quote_spans(words)
    who = [k if k in VOICES and k not in adapt.MUTE else None for k in adapt.quote_speakers(words, cast, carry, dialogue)]
    runs, k = [], 0
    for (q0, q1), sp in zip(spans, who):
        if q0 > k:
            runs.append((" ".join(words[k:q0]), None))
        runs.append((" ".join(words[q0:q1 + 1]), sp))
        k = q1 + 1
    if k < len(words):
        runs.append((" ".join(words[k:]), None))
    merged = []  # a quote read by the narrator joins the narration around it
    for text, sp in runs:
        if merged and sp is None and merged[-1][1] is None:
            merged[-1] = (merged[-1][0] + " " + text, None)
        else:
            merged.append((text, sp))
    return merged, who


def assemble(chapters: list[list[dict]], lead: float, speak) -> tuple[np.ndarray, list[dict], float]:
    """speak(text, speaker kind or None) -> float32 mono samples at SR. Returns the track, per-beat timings (with the
    time and speaker of each quote) and total seconds."""
    pieces, beats, t, carry, dialogue = [], [], 0.0, [], {}
    for ci, chapter in enumerate(chapters):
        pieces.append(np.zeros(round(lead * SR), np.float32))
        t += lead
        for bi, beat in enumerate(chapter):
            if bi and beat["cont"]:  # a sentence continuing the same shot: a breath, not a full pause
                pieces[-1] = pieces[-1][: round(GAP_CONT * SR)]
                t -= GAP - GAP_CONT
            runs, who = parts(beat["say"], beat["cast"], carry, dialogue)
            t0, quotes = t, []
            for k, (text, sp) in enumerate(runs):
                if k:
                    pieces.append(np.zeros(round(PART_GAP * SR), np.float32))
                    t += PART_GAP
                clip = np.asarray(speak(text, sp), np.float32)
                if sp is not None:
                    quotes.append({"speaker": sp, "start": round(t, 3), "end": round(t + len(clip) / SR, 3)})
                pieces.append(clip)
                t += len(clip) / SR
            entry = {"chapter": ci, "beat": bi, "start": round(t0, 3), "end": round(t, 3)}
            if who:  # one entry per quote (narrator-read quotes have speaker None), in quote order
                it = iter(quotes)
                entry["quotes"] = [next(it) if sp is not None else {"speaker": None} for sp in who]
            beats.append(entry)
            pieces.append(np.zeros(round(GAP * SR), np.float32))
            t += GAP
            for x in (adapt.NAMES.get(adapt.norm(w)) for w in beat["say"].split()):  # as adapt.build's carry
                if x in adapt.PEOPLE:
                    carry = [k for k in carry if k != x] + [x]
    pieces.append(np.zeros(round(TAIL * SR), np.float32))
    t += TAIL
    return np.concatenate(pieces), beats, round(t, 3)


def word_times(wav: Path) -> list[dict]:
    from faster_whisper import WhisperModel

    # Decode with ffmpeg, not PyAV: faster-whisper 1.2.1 passes metadata_errors, which PyAV 19 removed.
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    segments, _ = WhisperModel("base.en", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True)
    return [{"word": w.word.strip(), "start": w.start, "end": w.end} for s in segments for w in (s.words or [])]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--voice", default="am_michael")
    ap.add_argument("--speed", type=float, default=0.95)
    args = ap.parse_args()
    vdir = ROOT / "videos" / args.video
    chapters, lead = load_chapters(vdir)

    import soundfile as sf
    from kokoro_onnx import Kokoro

    kokoro = Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))

    have = set(kokoro.get_voices())

    def speak(text: str, who: str | None) -> np.ndarray:
        voice, speed = VOICES.get(who, (args.voice, args.speed)) if who else (args.voice, args.speed)
        if voice not in have:
            voice, speed = args.voice, args.speed
        samples, sr = kokoro.create(text, voice=voice, speed=speed, lang="en-gb" if voice.startswith("b") else "en-us")
        assert sr == SR, f"Kokoro returned {sr} Hz"
        return samples

    track, beats, total = assemble(chapters, lead, speak)
    wav = vdir / "voice.wav"
    sf.write(wav, track, SR)
    (vdir / "beats.json").write_text(json.dumps(
        {"voice": args.voice, "speed": args.speed, "duration": total, "beats": beats}, indent=1) + "\n", encoding="utf-8")
    words = word_times(wav)
    (vdir / "timestamps.json").write_text(json.dumps({"words": words}, indent=1) + "\n", encoding="utf-8")
    print(f"{args.video}: {len(beats)} beats, {total:.1f}s, {len(words)} words, voice {args.voice} x{args.speed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
