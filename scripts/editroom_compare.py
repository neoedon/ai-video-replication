#!/usr/bin/env python3
"""
Automate side-by-side comparison video assembly in Editroom via its native MCP server.
Requires Editroom.app on macOS Apple Silicon (https://github.com/robbietilton/Editroom).
"""
import argparse
import base64
import json
import os
import select
import shutil
import subprocess


DEFAULT_EDITROOM_BIN = "/Applications/Editroom.app/Contents/MacOS/Editroom"


class EditroomMCPClient:
    def __init__(self, editroom_bin=DEFAULT_EDITROOM_BIN, client_name="ai-video-replication"):
        if not os.path.exists(editroom_bin):
            raise FileNotFoundError(
                f"Editroom binary not found at {editroom_bin}. "
                "Install Editroom.app into /Applications or pass --editroom-bin."
            )
        self.proc = subprocess.Popen(
            [editroom_bin, "--mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self._id = 0
        self.rpc(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": client_name, "version": "1.0"},
            },
        )
        self.rpc("notifications/initialized", is_notif=True)

    def rpc(self, method, params=None, is_notif=False, timeout=240):
        msg = {"jsonrpc": "2.0", "method": method}
        if not is_notif:
            self._id += 1
            msg["id"] = self._id
        if params is not None:
            msg["params"] = params
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        if is_notif:
            return None
        r, _, _ = select.select([self.proc.stdout], [], [], timeout)
        if not r:
            raise TimeoutError(f"Editroom MCP timed out on {method}")
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError("Editroom MCP closed stdout unexpectedly")
        return json.loads(line)

    def tool(self, name, args=None):
        resp = self.rpc("tools/call", {"name": name, "arguments": args or {}})
        result = resp.get("result", {})
        if result.get("isError"):
            raise RuntimeError(f"Tool {name} failed: {result}")
        return result

    def close(self):
        self.proc.terminate()


def text_json(result):
    for item in result.get("content", []):
        if item.get("type") == "text":
            return json.loads(item["text"])
    return None


def main():
    parser = argparse.ArgumentParser(description="Build side-by-side comparison video via Editroom MCP")
    parser.add_argument("original", help="Path to original reference video")
    parser.add_argument("replicated", help="Path to AI replicated video")
    parser.add_argument("--left-label", default="Original", help="Top title for left video")
    parser.add_argument("--right-label", default="AI Replicated", help="Top title for right video")
    parser.add_argument("--name", default="comparison_output", help="Export filename (without .mp4)")
    parser.add_argument("--out-dir", default="./output", help="Directory to save exported MP4 and preview frame")
    parser.add_argument("--keep-right-audio", action="store_true", help="Do not mute right video audio")
    parser.add_argument("--editroom-bin", default=DEFAULT_EDITROOM_BIN, help="Path to Editroom binary")
    args = parser.parse_args()

    orig_path = os.path.abspath(args.original)
    repl_path = os.path.abspath(args.replicated)
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)

    client = EditroomMCPClient(editroom_bin=args.editroom_bin)
    try:
        proj = text_json(client.tool("get_project"))
        existing_ids = [c["id"] for c in proj.get("clips", [])]
        if existing_ids:
            client.tool("delete_clips", {"clip_ids": existing_ids})

        imp = text_json(client.tool("import_media", {"paths": [orig_path, repl_path]}))
        imported = imp["imported"]
        orig_asset = next(a for a in imported if os.path.abspath(a["path"]) == orig_path)
        repl_asset = next(a for a in imported if os.path.abspath(a["path"]) == repl_path)

        w = int(orig_asset["width"]) * 2
        h = int(orig_asset["height"])
        fps = orig_asset.get("fps", 30)
        duration = min(orig_asset["duration"], repl_asset["duration"])

        client.tool("set_sequence", {"width": w, "height": h, "fps": fps})
        c1 = text_json(client.tool("add_clip", {"asset_id": orig_asset["id"], "track": "V1", "start": 0, "duration": duration}))
        c2 = text_json(client.tool("add_clip", {"asset_id": repl_asset["id"], "track": "V2", "start": 0, "duration": duration}))

        v1_id = next(c["id"] for c in c1["added"] if c["track"].startswith("V"))
        v2_id = next(c["id"] for c in c2["added"] if c["track"].startswith("V"))
        a2_ids = [c["id"] for c in c2["added"] if c["track"].startswith("A")]

        client.tool("set_transform", {"clip_id": v1_id, "scale": 1.0, "x": -0.25, "y": 0.0})
        client.tool("set_transform", {"clip_id": v2_id, "scale": 1.0, "x": 0.25, "y": 0.0})
        if not args.keep_right_audio and a2_ids:
            client.tool("set_audio", {"clip_id": a2_ids[0], "gain_db": -60})

        t1 = text_json(client.tool("add_title", {"text": args.left_label, "start": 0, "duration": duration}))["added"]["id"]
        t2 = text_json(client.tool("add_title", {"text": args.right_label, "start": 0, "duration": duration}))["added"]["id"]

        client.tool("set_title_style", {"clip_id": t1, "x": 0.25, "y": 0.06, "size": 36, "color": "#FFFFFF", "bold": True})
        client.tool("set_title_style", {"clip_id": t2, "x": 0.75, "y": 0.06, "size": 36, "color": "#FFE066", "bold": True})

        frame = client.tool("get_frame", {"time": min(1.5, duration / 2)})
        for item in frame.get("content", []):
            if item.get("type") == "image":
                preview_path = os.path.join(out_dir, f"{args.name}_preview.png")
                with open(preview_path, "wb") as f:
                    f.write(base64.b64decode(item["data"]))
                print(f"Preview frame saved: {preview_path}")

        exp = text_json(
            client.tool(
                "export",
                {
                    "name": args.name,
                    "format": "mp4",
                    "quality": "high",
                    "codec": "h264",
                    "shape": "original",
                    "wait": True,
                },
            )
        )
        src_mp4 = exp["file"]
        dst_mp4 = os.path.join(out_dir, os.path.basename(src_mp4))
        shutil.copy2(src_mp4, dst_mp4)
        print(f"Exported MP4: {dst_mp4} ({exp['size']})")
    finally:
        client.close()


if __name__ == "__main__":
    main()
