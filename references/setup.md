# Environment Setup (macOS Apple Silicon)

Complete setup takes ~15 minutes. Requirements: Apple Silicon Mac (M1/M2/M3/M4, macOS 14+).

## 1. Install Core CLI Dependencies

```bash
brew install node ffmpeg
```

Verify `python3` (3.9+) and `ffprobe` are on `PATH`:

```bash
python3 --version && ffmpeg -version | head -n 1 && ffprobe -version | head -n 1
```

## 2. Install Editroom (23 MB Open-Source Native NLE with MCP)

1. Download the latest `Editroom.dmg` from GitHub Releases:
   `https://github.com/robbietilton/Editroom/releases/latest`
2. Drag `Editroom.app` into `/Applications/`.
3. Launch `Editroom.app` once (it starts its local MCP service on `127.0.0.1:47920/mcp` automatically).

## 3. Register Editroom MCP in Your Agent Client

Add `editroom` to `~/.gemini/config/mcp_config.json` (Antigravity) or your MCP client config:

```json
{
  "mcpServers": {
    "editroom": {
      "command": "/Applications/Editroom.app/Contents/MacOS/Editroom",
      "args": ["--mcp"]
    }
  }
}
```

**Verify**: In a fresh agent session, ask the agent to call `editroom` -> `get_project`. Returning a JSON project payload confirms all 43 native timeline tools are connected.

## 4. Install Higgsfield CLI & Official Skills

```bash
# 1. Install official Higgsfield CLI globally
npm i -g @higgsfield/cli

# 2. Authenticate via browser OAuth (uses your Higgsfield web plan credits)
higgsfield auth login

# 3. Verify login & credit balance
higgsfield account status
```

Optional — install official Higgsfield skills so your agent knows every model flag:

```bash
git clone --depth 1 https://github.com/higgsfield-ai/skills.git /tmp/hf-skills
mkdir -p ~/.gemini/config/skills
cp -R /tmp/hf-skills/higgsfield-* ~/.gemini/config/skills/
rm -rf /tmp/hf-skills
```

## 5. Typical Timing & Budget Benchmarks

| Stage | Typical Time | Typical Cost |
| :--- | :--- | :--- |
| Pre-flight probe, keyframe extraction & prompting | ~1 min | Free |
| Higgsfield 15–17s 720p V2V cloud generation | 5–9 min / clip (parallelizable) | 105–119 credits / clip (`ip_detected` auto-refunds 0 credits) |
| Editroom MCP assembly + `get_frame` QA + H.264 export | ~25 sec | Free (MIT open-source) |
| Zero-NLE `ffmpeg_compare.py` quick check | ~2 sec | Free |
