#!/usr/bin/env python3
"""
Zero-NLE 2-second side-by-side comparison MP4 renderer using local ffmpeg.
Cross-platform (macOS / Linux / Windows) quick visual QA before loading clips into an NLE.
"""
import argparse
import os
import subprocess


def main():
    p = argparse.ArgumentParser(description="Render side-by-side comparison MP4 with ffmpeg (no NLE needed)")
    p.add_argument("original", help="Left video path (original reference)")
    p.add_argument("replicated", help="Right video path (AI replicated)")
    p.add_argument("-o", "--output", required=True, help="Output MP4 path")
    p.add_argument("--height", type=int, default=720, help="Target per-clip height (default: 720)")
    p.add_argument("--duration", type=float, default=None, help="Optional trim duration in seconds")
    p.add_argument("--audio", choices=["left", "right", "none"], default="left", help="Audio source (default: left)")
    args = p.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    vf = (
        f"[0:v]scale=-2:{args.height},setsar=1[left];"
        f"[1:v]scale=-2:{args.height},setsar=1[right];"
        f"[left][right]hstack=inputs=2[v]"
    )
    cmd = ["ffmpeg", "-y", "-i", args.original, "-i", args.replicated]
    if args.duration:
        cmd += ["-t", str(args.duration)]
    cmd += ["-filter_complex", vf, "-map", "[v]"]
    if args.audio == "left":
        cmd += ["-map", "0:a?", "-c:a", "aac", "-b:a", "160k"]
    elif args.audio == "right":
        cmd += ["-map", "1:a?", "-c:a", "aac", "-b:a", "160k"]
    else:
        cmd += ["-an"]
    cmd += [
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-shortest",
        args.output,
    ]
    subprocess.run(cmd, check=True)
    print(f"Rendered: {args.output}")


if __name__ == "__main__":
    main()
