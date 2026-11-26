"""Stage 1: ask an LLM for a Hindi cartoon story or kavita, scene by scene."""

import json
import random

import requests

from .config import GEMINI_MODEL, gemini_key, tokenharbor

SYSTEM = (
    "Tum ek senior Hindi bal-kahani / kavita lekhak ho. Shuddh Hindi mein likho. "
    "Output sirf valid JSON, koi explanation nahi."
)

SCHEMA = (
    '{"title": "...", "kind": "kavita|kahani", "scenes": ['
    '{"narration": "<30-45 second ka bol, Hindi>", "visual": "<detailed cartoon scene '
    'description in English for an image model, flat 2D children cartoon style, '
    'same recurring characters>"}'
    "]}"
)


def _prompt(kind: str, topic: str, minutes: int, n_scenes: int) -> str:
    topic = topic.strip() or random.choice(
        [
            "ek chatur lomdi aur ghaas ke mahal ki khoj",
            "chanda ka beta jo roj thoda bada hota hai",
            "ek dosti bhara bakri-bagula",
            "paani ki bund ka safar samund tak",
            "ek nanhi train jo pahad chadhna seekhti hai",
            "pedh ke aashiyane mein holi",
            "aalsi shaheen jo hawa se dosti karta hai",
            "mausam ki jadui diary",
        ]
    )
    return (
        f"Ek {minutes} minute ki {'kavita (poem, chhand-baddh, pratyek scene 4-8 lines)' if kind == 'kavita' else 'cartoon kahani'} "
        f"likho, vishay: {topic}. Isse {n_scenes} scenes mein baanto — har scene ka narration "
        f"lagbhag 20-35 second ka bolna hai (kavita mein lagbhag 60-90 shabd, kahani mein 55-75 shabd). "
        f"Characters consistent rakhho (naam do). Har scene ke liye ek English 'visual' prompt do: "
        f"flat 2D children's cartoon illustration, bright colours, same characters, 16:9.\n"
        f"Sirf JSON do is format mein: {SCHEMA}"
    )


def _gemini(prompt: str) -> str | None:
    key = gemini_key()
    if not key:
        return None
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        params={"key": key},
        json={
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": SYSTEM}]},
            "generationConfig": {"temperature": 1.0, "responseMimeType": "application/json"},
        },
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


def _tokenharbor(prompt: str) -> str | None:
    base, key = tokenharbor()
    if not base or not key:
        return None
    from openai import OpenAI

    client = OpenAI(base_url=base, api_key=key, timeout=180)
    for model in ("SCORE_MODEL", "FALLBACK_MODEL"):
        import os

        m = os.environ.get(model, "").strip()
        if not m:
            continue
        try:
            resp = client.chat.completions.create(
                model=m,
                messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
                temperature=1.0,
            )
            return resp.choices[0].message.content
        except Exception:
            continue
    return None


def _parse(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text[text.index("{") : text.rindex("}") + 1])
    scenes = [s for s in data["scenes"] if s.get("narration") and s.get("visual")]
    if len(scenes) < 2:
        raise ValueError(f"only {len(scenes)} usable scenes")
    data["scenes"] = scenes
    return data


def make_story(kind: str, topic: str, minutes: int) -> dict:
    n_scenes = max(6, round(minutes * 60 / 27))
    prompt = _prompt(kind, topic, minutes, n_scenes)
    last_err = None
    for backend in (_gemini, _tokenharbor):
        try:
            text = backend(prompt)
            if text:
                return _parse(text)
        except Exception as e:  # try the next backend
            last_err = e
    raise RuntimeError(f"story generation failed: {last_err}")
