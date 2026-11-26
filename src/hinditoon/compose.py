"""Stage 4: compose scenes (image + voiceover, slow zoom) into the final MP4."""

import os
import subprocess
from pathlib import Path

from .config import W, H
from .voice import duration


def render_scene_clip(img: str, audio: str, out: str, fps: int = 30) -> float:
    dur = duration(audio) + 0.8
    frames = max(1, int(dur * fps) + 1)
    vf = (
        f"scale={W * 2}:{H * 2},zoompan=z='min(zoom+0.0006,1.14)':"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={fps},"
        f"fade=t=in:st=0:d=0.6,fade=t=out:st={dur - 0.6:.2f}:d=0.6,format=yuv420p"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-loop", "1", "-i", img, "-i", audio,
         "-t", f"{dur:.3f}", "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "160k", "-shortest", out],
        check=True,
    )
    return dur


def concat(clips: list[str], out: str) -> None:
    listing = Path(out).with_suffix(".txt")
    listing.write_text("".join(f"file '{os.path.abspath(c)}'\n" for c in clips), encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", str(listing), "-c", "copy", out],
        check=True,
    )
    listing.unlink()
