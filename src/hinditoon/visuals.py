"""Stage 2: scene visuals — Gemini image gen, with a Pillow cartoon fallback."""

import base64
import io

import requests
from PIL import Image, ImageDraw

from .config import GEMINI_IMAGE_MODEL, W, H, gemini_key

PALETTES = [
    [(252, 228, 178), (247, 169, 117), (94, 155, 115), (60, 90, 130)],
    [(214, 234, 248), (163, 200, 236), (233, 196, 106), (42, 157, 143)],
    [(255, 221, 229), (244, 172, 183), (139, 200, 150), (86, 120, 190)],
]


def _gemini_image(visual: str, n: int) -> Image.Image | None:
    key = gemini_key()
    if not key:
        return None
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_IMAGE_MODEL}:generateContent",
        params={"key": key},
        json={
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": (
                                f"Flat 2D children's cartoon illustration, bright cheerful colours, "
                                f"clean shapes, 16:9. Scene {n}: {visual}. No text, no words in the image."
                            )
                        }
                    ]
                }
            ],
            "generationConfig": {"responseModalities": ["IMAGE"]},
        },
        timeout=180,
    )
    if r.status_code != 200:
        return None
    for part in r.json()["candidates"][0]["content"]["parts"]:
        data = part.get("inlineData")
        if data:
            return Image.open(io.BytesIO(base64.b64decode(data["data"]))).convert("RGB")
    return None


def _fallback_scene(n: int, seed_text: str) -> Image.Image:
    """Procedural flat-cartoon landscape so the pipeline never stalls."""
    pal = PALETTES[n % len(PALETTES)]
    img = Image.new("RGB", (W, H), pal[0])
    d = ImageDraw.Draw(img)
    d.ellipse([W - 260, 60, W - 140, 180], fill=pal[1])  # sun/moon
    for i, (cx, r) in enumerate([(180, 190), (520, 260), (980, 220)]):
        d.polygon([(cx - r, H), (cx, H - r - 40), (cx + r, H)], fill=pal[2] if (i + n) % 2 else pal[3])
    d.rectangle([0, H - 90, W, H], fill=pal[3])
    # a simple bird character
    x, y = 200 + (n * 137) % 800, 220 + (n * 61) % 160
    d.ellipse([x - 45, y - 35, x + 45, y + 35], fill="white", outline="black", width=4)
    d.ellipse([x + 40, y - 60, x + 95, y - 5], fill="white", outline="black", width=4)
    d.polygon([(x + 90, y - 40), (x + 120, y - 33), (x + 90, y - 25)], fill=(247, 169, 60))
    d.ellipse([x + 62, y - 48, x + 76, y - 34], fill="black")
    d.arc([x - 150, y - 10, x - 40, y + 60], 200, 320, fill="black", width=6)
    return img


def render_scene(visual: str, n: int, out: str) -> Image.Image:
    img = _gemini_image(visual, n)
    if img is None:
        img = _fallback_scene(n, visual)
    img = img.resize((W, H)) if img.size != (W, H) else img
    img.save(out, "PNG")
    return img
