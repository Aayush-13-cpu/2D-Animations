"""Voice one video with Kokoro (CPU, Apache-2.0) and time it (runs on GitHub Actions, not locally).

python engine/narrate.py <video_id> [--voice am_michael] [--speed 0.95]

Reads videos/<id>/source.json (chapters -> beats -> "say", from a content repo) or videos/<id>/script.txt
(one beat per line). Writes videos/<id>/voice.wav (not committed), beats.json (when each beat is spoken) and
timestamps.json (Whisper word timings).
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 24000  # Kokoro's output rate
GAP, TAIL = 0.45, 1.0  # pause between beats, hold at the very end (seconds)
LEAD_CHAPTER, LEAD_SCRIPT = 1.6, 0.3  # silence before each chapter (holds its title card) / before a plain script


def load_chapters(vdir: Path) -> tuple[list[list[str]], float]:
    """Narration lines grouped by chapter, and the lead-in before each chapter."""
    src = vdir / "source.json"
    if src.exists():
        chapters = [[b["say"].strip() for b in ch["beats"]] for ch in json.loads(src.read_text(encoding="utf-8"))["chapters"]]
        lead = LEAD_CHAPTER
    else:
        chapters = [[line.strip() for line in (vdir / "script.txt").read_text(encoding="utf-8").splitlines() if line.strip()]]
        lead = LEAD_SCRIPT
    if not any(chapters) or any(not say for ch in chapters for say in ch):
        raise SystemExit(f"{vdir}: empty narration")
    return chapters, lead


def assemble(chapters: list[list[str]], lead: float, speak) -> tuple[np.ndarray, list[dict], float]:
    """speak(text) -> float32 mono samples at SR. Returns the track, per-beat timings and total seconds."""
    pieces, beats, t = [], [], 0.0
    for ci, says in enumerate(chapters):
        pieces.append(np.zeros(round(lead * SR), np.float32))
        t += lead
        for bi, say in enumerate(says):
            clip = np.asarray(speak(say), np.float32)
            beats.append({"chapter": ci, "beat": bi, "start": round(t, 3), "end": round(t + len(clip) / SR, 3)})
            pieces += [clip, np.zeros(round(GAP * SR), np.float32)]
            t += len(clip) / SR + GAP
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

    def speak(text: str) -> np.ndarray:
        samples, sr = kokoro.create(text, voice=args.voice, speed=args.speed, lang="en-us")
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
