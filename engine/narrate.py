"""Voice one video with Kokoro (CPU, Apache-2.0) and time it (runs on GitHub Actions, not locally).

python engine/narrate.py <video_id> [--voice am_michael] [--speed 0.95]

Reads videos/<id>/script.json. The narrator reads the narration lines; every spoken line is voiced by the character
the script says speaks it (their own `voice`, else VOICES by their art), with its delivery. Writes voice.wav (not
committed), beats.json (when each scene is spoken and when each spoken line starts and ends) and timestamps.json
(Whisper word timings).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "schemas"))
import script_schema  # noqa: E402

SR = 24000  # Kokoro's output rate
GAP, PART_GAP, TAIL, LEAD = 0.45, 0.12, 1.0, 1.6  # pause between scenes / between voices / hold at the end / before a chapter
# art -> (Kokoro voice, speed) for a character's lines; b*_ voices are British English
VOICES = {"jesus": ("bm_george", 0.92), "angel": ("bm_lewis", 0.9), "mary": ("af_heart", 0.95), "woman": ("af_bella", 0.97),
          "widow": ("bf_isabella", 0.92), "nun": ("bf_emma", 0.95), "dancer": ("af_bella", 1.0), "child": ("af_sky", 1.05),
          "man": ("am_adam", 0.97), "elder": ("bm_daniel", 0.9), "shepherd": ("am_eric", 0.97), "farmer": ("am_eric", 0.97),
          "master": ("bm_fable", 0.9), "monk": ("bm_daniel", 0.92), "seeker": ("am_liam", 1.0), "samurai": ("am_onyx", 0.92),
          "nasruddin": ("am_puck", 1.0), "rabbi": ("bm_daniel", 0.9), "jack": ("am_onyx", 0.85), "herojack": ("am_fenrir", 1.0),
          "jane": ("bf_emma", 1.0), "gent": ("bm_lewis", 0.95), "workman": ("am_eric", 1.0), "lady": ("bf_isabella", 0.97),
          "maid": ("bf_lily", 1.0), "constable": ("bm_daniel", 0.95), "soldier": ("am_fenrir", 0.95), "mayor": ("bm_george", 0.9),
          "duke": ("bm_fable", 0.88), "urchin": ("af_sky", 1.08), "townsman": ("am_adam", 0.95), "townswoman": ("af_bella", 0.95),
          "emperor": ("bm_george", 0.85), "householder": ("am_adam", 0.95), "servant": ("am_eric", 1.0), "king": ("bm_george", 0.9),
          "pharisee": ("bm_daniel", 0.9), "beggar": ("am_eric", 0.95), "blind": ("bm_daniel", 0.95), "golem": ("am_onyx", 0.8),
          "doom": ("bm_george", 0.86), "doom_ultimate": ("bm_george", 0.86), "doom_1602": ("bm_george", 0.86),
          "doom_god": ("bm_george", 0.84), "doom_iron": ("bm_george", 0.88), "doom_2099": ("bm_george", 0.88),
          "doom_6160": ("am_liam", 0.9), "doombot": ("am_onyx", 0.9), "victor": ("bm_lewis", 0.98), "reed": ("am_liam", 1.0),
          "sue": ("af_sarah", 1.0), "ben": ("am_echo", 0.95), "johnny": ("am_puck", 1.05), "cynthia": ("bf_isabella", 0.95),
          "werner": ("bm_daniel", 0.95), "mephisto": ("am_fenrir", 0.85), "strange": ("bm_lewis", 0.92)}
DELIVERY = {"normal": (1.0, 1.0), "soft": (0.96, 0.8), "whisper": (0.92, 0.6), "shout": (1.06, 1.0), "slow": (0.88, 1.0),
            "fast": (1.1, 1.0)}  # speed factor, loudness


def runs(beat: dict) -> list[tuple[str, str | None, str, float]]:
    """The scene as voiced runs: (text, speaker id or None = narrator, delivery, pause after). Consecutive lines by the
    same voice with the same delivery and no pause are read in one breath."""
    out = []
    for ln in beat["lines"]:
        who = None if ln["by"] == "narrator" else ln["by"]
        if out and out[-1][1] == who and out[-1][2] == ln["delivery"] and not out[-1][3]:
            out[-1] = (out[-1][0] + " " + ln["say"], who, ln["delivery"], ln.get("pause", 0))
        else:
            out.append((ln["say"], who, ln["delivery"], ln.get("pause", 0)))
    return out


def assemble(beats: list[dict], speak) -> tuple[np.ndarray, list[dict], float]:
    """speak(text, speaker id or None, delivery) -> float32 mono samples at SR. Returns the track, per-scene timings
    (with the time of each spoken run) and total seconds."""
    pieces, timed, t = [], [], 0.0
    for b in beats:
        if b["beat"] == 0:
            pieces.append(np.zeros(round(LEAD * SR), np.float32))
            t += LEAD
        t0, spoken = t, []
        for k, (text, who, delivery, pause) in enumerate(runs(b)):
            if k:
                pieces.append(np.zeros(round(PART_GAP * SR), np.float32))
                t += PART_GAP
            clip = np.asarray(speak(text, who, delivery), np.float32)
            if who:
                spoken.append({"speaker": who, "start": round(t, 3), "end": round(t + len(clip) / SR, 3)})
            pieces.append(clip)
            t += len(clip) / SR
            if pause:
                pieces.append(np.zeros(round(pause * SR), np.float32))
                t += pause
        timed.append({"chapter": b["chapter"], "beat": b["beat"], "start": round(t0, 3), "end": round(t, 3), "spoken": spoken})
        pieces.append(np.zeros(round(GAP * SR), np.float32))
        t += GAP
    pieces.append(np.zeros(round(TAIL * SR), np.float32))
    t += TAIL
    return np.concatenate(pieces), timed, round(t, 3)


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
    script = script_schema.load(args.video)
    cast = script.characters

    import soundfile as sf
    from kokoro_onnx import Kokoro

    kokoro = Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))

    have = set(kokoro.get_voices())

    def speak(text: str, who: str | None, delivery: str) -> np.ndarray:
        voice, speed = (args.voice, args.speed)
        if who:
            c = cast[who]
            voice, speed = VOICES.get(c.art, (args.voice, args.speed))
            voice, speed = c.voice or voice, c.speed or speed
        if voice not in have:
            print(f"::warning::voice {voice} not in Kokoro; {who} read by the narrator", file=sys.stderr)
            voice, speed = args.voice, args.speed
        k, gain = DELIVERY[delivery]
        samples, sr = kokoro.create(text, voice=voice, speed=speed * k, lang="en-gb" if voice.startswith("b") else "en-us")
        assert sr == SR, f"Kokoro returned {sr} Hz"
        return samples * gain

    track, beats, total = assemble(script_schema.beats(script), speak)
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
