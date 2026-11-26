# Hindi Toon Studio

Poore tarah se automated Hindi content studio: **bina kisi insaan ke** ek command par
~5 minute ki cartoon movie (kahani) ya kavita-video ban jaata hai — script LLM se,
scene images Gemini se (ya procedural fallback), narration edge-tts ki Hindi voice se,
aur final MP4 ffmpeg se.

## Chalane ka tareeqa

```bash
uv sync                      # ek baar
uv run hinditoon run --type kavita   # 5 min ki kavita video
uv run hinditoon run --type kahani --minutes 5
uv run hinditoon auto --every 3600   # har ghante naya video, koi human nahi
```

Output: `out/<timestamp>-<title>/final.mp4`

## API keys

Is repo mein koi key store nahi hoti. Runtime par keys in files se load hoti hain
(`HINDITOON_ENV` se override karo):

- `~/Desktop/Myanatomy/formflow-ai/backend/.env` → `GEMINI_API_KEY` (script + images)
- `~/Desktop/Myanatomy/viral-clipper/.env` → `TOKENHARBOR_*` (LLM fallback)

TTS (hi-IN-MadhurNeural) keyless edge-tts se hai. Gemini image fail ho to Pillow
procedural cartoon fallback chalta hai, LLM fail ho to TokenHarbor fallback —
pipeline kabhi rukti nahi.

## Pipeline

1. `story.py` — Gemini/TokenHarbor se scenes JSON (title, narration, visual)
2. `visuals.py` — har scene ki cartoon image
3. `voice.py` — Hindi voiceover (edge-tts)
4. `compose.py` — slow-zoom clips + fade, concat → `final.mp4`
