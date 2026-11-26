"""Stage 3: Hindi voiceover with edge-tts (no API key needed)."""

import asyncio
import subprocess

import edge_tts

from .config import TTS_VOICE


def speak(text: str, out: str, voice: str = TTS_VOICE) -> None:
    async def _go():
        com = edge_tts.Communicate(text, voice, rate="-4%")
        await com.save(out)

    asyncio.run(_go())


def duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())
