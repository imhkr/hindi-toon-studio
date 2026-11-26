"""Configuration and API-key loading.

Keys are NOT stored in this repo. At runtime we load them from the
.senv files of sibling projects (formflow-ai, viral-clipper) the owner
pointed us at, or from HINDITOON_ENV (colon-separated paths).
"""

import os
from pathlib import Path

DEFAULT_KEY_SOURCES = [
    Path.home() / "Desktop/Myanatomy/formflow-ai/backend/.env",
    Path.home() / "Desktop/Myanatomy/viral-clipper/.env",
]

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_IMAGE_MODEL = "gemini-2.5-flash-image"
TTS_VOICE = "hi-IN-MadhurNeural"
W, H = 1280, 720


def load_keys() -> dict:
    """Source API keys from the configured .env files into os.environ."""
    paths = os.environ.get("HINDITOON_ENV")
    sources = (
        [Path(p) for p in paths.split(":") if p.strip()]
        if paths
        else DEFAULT_KEY_SOURCES
    )
    loaded = []
    for p in sources:
        if not p.is_file():
            continue
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and val:
                os.environ.setdefault(key, val)
                loaded.append(key)
    return {"sources": [str(p) for p in sources if p.is_file()], "keys": loaded}


def gemini_key() -> str:
    return os.environ.get("GEMINI_API_KEY", "").strip()


def tokenharbor() -> tuple[str, str]:
    return (
        os.environ.get("TOKENHARBOR_BASE_URL", "").strip().rstrip("/"),
        os.environ.get("TOKENHARBOR_API_KEY", "").strip(),
    )
