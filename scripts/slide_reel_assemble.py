#!/usr/bin/env python3
"""
Route 5 helper: Assemble a frame-accurate kinetic slide / poster montage reel from still images
with optional audio synced from the original reference video.

Manifest JSON format:
[
  {"image": "./slides/S01.png", "duration": 0.45},
  {"image": "./slides/S02.png", "duration": 0.50}
]
"""
import argparse
import json
import os
import subprocess
import tempfile


def main():
    p = argparse.ArgumentParser(description="Assemble frame-accurate kinetic slide reel via ffmpeg")
    p.add_argument("--manifest", required=True, help="JSON list of {image, duration} entries")
    p.add_argument("--out", required=True, help="Output MP4 path")
    p.add_argument("--audio-from", default=None, help="Optional reference video/audio file to mux audio from")
    p.add_argument("--width", type=int, default=1080, help="Output width (default: 1080)")
    p.add_argument("--height", type=int, default=1920, help="Output height (default: 1920)")
    p.add_argument("--fps", type=int, default=30, help="Output frame rate (default: 30)")
    args = p.parse_args()

    with open(args.manifest, "r", encoding="utf-8") as f:
        slides = json.load(f)
    if not slides:
        raise ValueError("Manifest is empty")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    manifest_dir = os.path.dirname(os.path.abspath(args.manifest))

    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        concat_path = tf.name
        last_img = None
        for item in slides:
            img_path = item["image"]
            if not os.path.isabs(img_path):
                img_path = os.path.abspath(os.path.join(manifest_dir, img_path))
            if not os.path.exists(img_path):
                raise FileNotFoundError(f"Slide image not found: {img_path}")
            dur = float(item["duration"])
            escaped = img_path.replace("'", "'\\''")
            tf.write(f"file '{escaped}'\n")
            tf.write(f"duration {dur:.4f}\n")
            last_img = escaped
        # ffmpeg concat demuxer requires repeating the final file without duration
        tf.write(f"file '{last_img}'\n")

    try:
        vf = (
            f"scale={args.width}:{args.height}:force_original_aspect_ratio=increase,"
            f"crop={args.width}:{args.height},fps={args.fps},setsar=1"
        )
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_path]
        if args.audio_from:
            cmd += ["-i", args.audio_from, "-map", "0:v:0", "-map", "1:a:0?", "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += [
            "-vf", vf,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            args.out,
        ]
        subprocess.run(cmd, check=True)
        print(f"Assembled slide reel: {args.out} ({len(slides)} slides)")
    finally:
        if os.path.exists(concat_path):
            os.remove(concat_path)


if __name__ == "__main__":
    main()
