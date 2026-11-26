"""hinditoon run — poora video bina kisi insaan ke."""

import argparse
import json
import re
import sys
import time
from pathlib import Path

from .compose import concat, render_scene_clip
from .config import load_keys
from .story import make_story
from .visuals import render_scene
from .voice import duration, speak


def slugify(text: str) -> str:
    s = re.sub(r"[^\w\s-]", "", text).strip()[:40]
    return re.sub(r"[\s_]+", "-", s).lower() or "video"


def produce(kind: str, topic: str, minutes: int, out_root: str) -> Path:
    keys = load_keys()
    print(f"[keys] sources: {keys['sources'] or '(none found)'}")

    print("[1/4] kahani/kavita likhi ja rahi hai…")
    story = make_story(kind, topic, minutes)
    print(f"      {story.get('title', '')} — {len(story['scenes'])} scenes")

    proj = Path(out_root) / f"{int(time.time())}-{slugify(story.get('title', 'video'))}"
    (proj / "images").mkdir(parents=True, exist_ok=True)
    (proj / "audio").mkdir(exist_ok=True)
    (proj / "clips").mkdir(exist_ok=True)
    (proj / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")

    print("[2/4] visuals + [3/4] voiceover…")
    total = 0.0
    clips = []
    for i, scene in enumerate(story["scenes"], 1):
        img = proj / "images" / f"scene-{i:02d}.png"
        aud = proj / "audio" / f"scene-{i:02d}.mp3"
        clip = proj / "clips" / f"scene-{i:02d}.mp4"
        try:
            render_scene(scene["visual"], i, str(img))
            tag = "gemini"
        except Exception as e:
            from .visuals import _fallback_scene
            _fallback_scene(i, scene["visual"]).save(img)
            tag = f"pillow ({e.__class__.__name__})"
        try:
            speak(scene["narration"], str(aud))
        except Exception as e:
            print(f"      scene {i} TTS failed: {e}")
            continue
        try:
            total += render_scene_clip(str(img), str(aud), str(clip))
            clips.append(str(clip))
            print(f"      scene {i:02d} ok ({tag}, {duration(aud):.0f}s)")
        except Exception as e:
            print(f"      scene {i} compose failed: {e}")

    if not clips:
        raise RuntimeError("koi scene compose nahi hua")

    print("[4/4] final video…")
    final = proj / "final.mp4"
    concat(clips, str(final))
    print(f"DONE {final} ({total / 60:.1f} min)")
    return final


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="hinditoon", description="Automated Hindi cartoon / kavita videos")
    sub = ap.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="ek video banao")
    run.add_argument("--type", choices=["kavita", "kahani"], default="kavita")
    run.add_argument("--topic", default="", help="khali chhodo to random topic")
    run.add_argument("--minutes", type=int, default=5)
    run.add_argument("--out", default="out")

    auto = sub.add_parser("auto", help="chalta rahe — har gap par naya video, bina human")
    auto.add_argument("--every", type=int, default=3600, help="seconds between videos")
    auto.add_argument("--max", type=int, default=0, help="0 = infinite")
    auto.add_argument("--type", choices=["kavita", "kahani"], default="kahani")
    auto.add_argument("--minutes", type=int, default=5)
    auto.add_argument("--out", default="out")

    args = ap.parse_args(argv)
    if args.cmd == "run":
        produce(args.type, args.topic, args.minutes, args.out)
        return 0
    made = 0
    while True:
        try:
            produce(args.type, "", args.minutes, args.out)
            made += 1
        except Exception as e:
            print(f"[auto] run failed: {e}", file=sys.stderr)
        if args.max and made >= args.max:
            return 0
        time.sleep(args.every)


if __name__ == "__main__":
    raise SystemExit(main())
