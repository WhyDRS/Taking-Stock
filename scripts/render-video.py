#!/usr/bin/env python3
"""Render authorized local episode audio with Taking Stock branding."""

import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

LOGO = Path(__file__).resolve().parents[1] / "img" / "Taking Stock Logo 3000.png"

FILTER = (
    "[1:v]scale=560:560:force_original_aspect_ratio=decrease,"
    "pad=1280:720:(ow-iw)/2:36:color=0x161520,setsar=1[card];"
    "[0:a]aformat=channel_layouts=mono,showwaves=s=880x52:mode=line:"
    "rate=24:colors=0xae9add[wave];"
    "[card][wave]overlay=(W-w)/2:610:shortest=1,"
    "drawtext=text=WhyDRS.org:fontcolor=white:fontsize=28:"
    "x=(w-tw)/2:y=674,format=yuv420p[video]"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path, help="a local episode recording")
    parser.add_argument("output", type=Path, help="new .mp4 path")
    args = parser.parse_args()
    if not args.audio.is_file():
        parser.error("input must be a local audio file")
    if args.output.suffix.lower() != ".mp4":
        parser.error("output must end in .mp4")
    if args.output.exists() or args.output.is_symlink():
        parser.error("refusing to overwrite an existing file")
    try:
        with tempfile.TemporaryDirectory(prefix="taking-stock-video-") as folder:
            temporary = Path(folder) / "episode.mp4"
            subprocess.run([
                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
                "-protocol_whitelist", "file,pipe", "-i", str(args.audio.resolve()),
                "-loop", "1", "-framerate", "24", "-i", str(LOGO),
                "-filter_complex", FILTER, "-map", "[video]", "-map", "0:a:0",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                str(temporary),
            ], check=True)
            stream = args.output.open("xb")
            try:
                with stream, temporary.open("rb") as source:
                    shutil.copyfileobj(source, stream)
            except OSError:
                args.output.unlink(missing_ok=True)
                raise
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Video render failed: {error}\n")
    print(f"Video saved to {args.output}")


if __name__ == "__main__":
    main()
