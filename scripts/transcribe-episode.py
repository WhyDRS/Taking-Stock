#!/usr/bin/env python3
"""Create a local, editable podcast transcript draft and matching captions."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path, help="local recording you are authorized to use")
    parser.add_argument("episode", help="stable episode slug, e.g. 2025-01-15")
    parser.add_argument("--model", type=Path, required=True, help="local whisper.cpp model")
    parser.add_argument("--whisper", default="whisper-cli")
    parser.add_argument("--language", default="en", help="language code or auto")
    parser.add_argument("--output", type=Path, required=True, help="draft output root (outside the repo)")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.episode):
        parser.error("episode slug must contain only lowercase letters, numbers, and dashes")
    for path in (args.audio, args.model):
        if not path.is_file():
            parser.error(f"local file not found: {path}")

    destination = args.output / args.episode
    if destination.exists() or destination.is_symlink():
        parser.error(f"refusing to overwrite {destination}")

    try:
        with tempfile.TemporaryDirectory(prefix="taking-stock-") as work:
            temp = Path(work)
            wave = temp / "audio.wav"
            stem = temp / "transcript"
            subprocess.run([
                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
                "-protocol_whitelist", "file,pipe", "-i", str(args.audio.resolve()),
                "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wave),
            ], check=True)
            subprocess.run([
                args.whisper, "-m", str(args.model.resolve()), "-f", str(wave),
                "-l", args.language, "-otxt", "-ovtt", "-of", str(stem),
            ], check=True)

            text = stem.with_suffix(".txt").read_text(encoding="utf-8").strip()
            captions = stem.with_suffix(".vtt").read_text(encoding="utf-8-sig")
            if not text or not captions.startswith("WEBVTT") or not re.search(
                r"(?m)^\d[\d:.]* --> \d[\d:.]*", captions
            ):
                raise ValueError("no usable transcript or timed captions were produced")

            destination.mkdir(parents=True, exist_ok=False)
            try:
                (destination / "transcript.md").write_text(
                    f"# Transcript: {args.episode}\n\n"
                    "> Machine-generated draft. Review against the recording before sharing.\n\n"
                    + text + "\n",
                    encoding="utf-8",
                )
                shutil.copyfile(stem.with_suffix(".vtt"), destination / "captions.vtt")
            except OSError:
                for name in ("transcript.md", "captions.vtt"):
                    (destination / name).unlink(missing_ok=True)
                destination.rmdir()
                raise
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        parser.exit(1, f"Transcription failed: {error}\n")

    print(f"Draft saved to {destination}")


if __name__ == "__main__":
    main()
