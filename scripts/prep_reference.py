#!/usr/bin/env python3
"""
Pre-flight reference video breakdown & normalization for AI Video-to-Video (V2V) replication.
1. Probes exact resolution, aspect ratio, FPS, duration, and audio presence via ffprobe.
2. Extracts keyframe stills at a configurable FPS for visual shot breakdown.
3. Transcodes a clean 720p H.264 (yuv420p) + AAC reference clip capped to max_duration.
"""
import argparse
import json
import math
import os
import subprocess


def probe(path: str) -> dict:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
        "-of", "json",
        path,
    ]
    data = json.loads(subprocess.check_output(cmd).decode("utf-8"))
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    if not v_stream:
        raise RuntimeError(f"No video stream found in {path}")
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    w, h = int(v_stream["width"]), int(v_stream["height"])
    num, den = v_stream["r_frame_rate"].split("/")
    fps = round(float(num) / float(den), 3)
    duration = round(float(data["format"]["duration"]), 3)
    g = math.gcd(w, h)
    return {
        "source": os.path.abspath(path),
        "width": w,
        "height": h,
        "aspect_ratio": f"{w // g}:{h // g}",
        "codec": v_stream.get("codec_name"),
        "fps": fps,
        "duration": duration,
        "has_audio": has_audio,
    }


def compute_target_scale(w: int, h: int, short_edge: int = 720) -> tuple[int, int]:
    """Scale so the shorter edge is short_edge (rounded to even pixels), never upscaling."""
    if min(w, h) <= short_edge:
        return (w - w % 2, h - h % 2)
    scale = short_edge / min(w, h)
    tw = int(round(w * scale / 2.0)) * 2
    th = int(round(h * scale / 2.0)) * 2
    return (max(2, tw), max(2, th))


def main():
    p = argparse.ArgumentParser(description="Pre-flight probe, keyframe extraction, and 720p H.264 normalization")
    p.add_argument("source", help="Input reference video path")
    p.add_argument("--out-dir", default="./work", help="Output working directory (default: ./work)")
    p.add_argument("--max-duration", type=float, default=15.0, help="Max duration in seconds (default: 15.0; 0 = full)")
    p.add_argument("--short-edge", type=int, default=720, help="Target short-edge resolution (default: 720)")
    p.add_argument("--fps-extract", type=float, default=0.5, help="Keyframe extraction rate in fps (default: 0.5)")
    args = p.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    frames_dir = os.path.join(args.out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    info = probe(args.source)
    tw, th = compute_target_scale(info["width"], info["height"], args.short_edge)
    out_video = os.path.join(args.out_dir, f"ref_{args.short_edge}p.mp4")

    cmd = ["ffmpeg", "-y", "-i", args.source]
    if args.max_duration and args.max_duration > 0:
        cmd += ["-t", str(args.max_duration)]
    cmd += [
        "-vf", f"scale={tw}:{th}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        out_video,
    ]
    subprocess.run(cmd, check=True)

    extract_cmd = [
        "ffmpeg", "-y", "-i", out_video,
        "-vf", f"fps={args.fps_extract}",
        "-q:v", "3",
        os.path.join(frames_dir, "f_%02d.jpg"),
    ]
    subprocess.run(extract_cmd, check=True)

    extracted = sorted(f for f in os.listdir(frames_dir) if f.endswith(".jpg"))
    info["normalized_video"] = os.path.abspath(out_video)
    info["normalized_resolution"] = f"{tw}x{th}"
    info["extracted_frames"] = [os.path.abspath(os.path.join(frames_dir, f)) for f in extracted]

    meta_path = os.path.join(args.out_dir, "reference_meta.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)

    print(json.dumps(info, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
