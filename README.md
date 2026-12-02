# AI Video Replication Skill (`ai-video-replication`)

A general-purpose Agent Skill & utility toolkit for industrialized **AI Video-to-Video (V2V) replication**: turning any reference video (product ad, brand film, title sequence, narrative commercial, or rapid-cut montage) into a brand-new replicated video with automated side-by-side QA and NLE delivery.

```mermaid
flowchart LR
    A["1. Reference Video<br/>(Ad / Brand Film / Montage)"] --> B["2. Pre-flight Breakdown<br/>prep_reference.py (ffprobe + keyframes + 720p)"]
    B --> C["3. 5-Route Generation<br/>Higgsfield CLI or any V2V / I2V / Image-Gen backend"]
    C --> D["4. Automated Side-by-Side QA<br/>ffmpeg_compare.py / Editroom MCP"]
    D --> E["5. Delivery / Finishing<br/>Direct MP4 or DaVinci Resolve FCPXML"]
```

## What's Inside

- **`SKILL.md`** — Core Agent Skill instructions (5-route decision matrix, prompting iron rules, QA checklist).
- **`references/`**
  - `setup.md` — One-time environment setup (Homebrew, Editroom MCP, Higgsfield CLI & Skills, cost/time benchmarks).
  - `prompting-and-routes.md` — Complete CLI templates for all 5 replication routes, Timeline Prompting, and anti-CGI texture guards.
  - `editroom-and-davinci.md` — Editroom MCP standard prompt, 5 battle-tested pitfalls, and DaVinci Resolve Free handoff.
- **`scripts/`** (Zero pip dependencies — Python 3 stdlib + `ffmpeg`/`ffprobe` only)
  - `prep_reference.py` — Probes metadata, extracts keyframes for visual breakdown, and normalizes to 720p H.264.
  - `ffmpeg_compare.py` — Cross-platform 2-second zero-NLE side-by-side comparison MP4 renderer.
  - `editroom_compare.py` — Automated side-by-side assembly, top labels, audio muting, preview frame QA, and MP4 export via Editroom MCP (macOS).
  - `slide_reel_assemble.py` — Frame-accurate kinetic slide / poster montage assembler (Route 5).
  - `davinci_build.py` — Generates DaVinci Resolve Free FCPXML 1.9 timelines and Lua manifests.

## 5 Universal Replication Routes

| Route | Use Case | Default Engine / Approach |
| :--- | :--- | :--- |
| **1. Material / Lighting Restyle** | Keep framing & silhouette; swap materials, lighting, palette | `seedance_2_5 --mode video_edit` |
| **2. Commercial / Title Reskin** | Keep rhythm & music; swap copy, credits, brand | `ad_multiplier_v2 --mode recreate` |
| **3. Timeline-Scripted Rebuild** | High-freedom concept film rebuild or `ip_detected` fallback | `seedance_2_5 --mode omni_reference` + Timeline Prompt |
| **4. Zero-Clone Multi-Image Reshoot** | 100% original cast, hero product, and setting | Pre-generated reference stills + `--image-references` |
| **5. Frame-Accurate Kinetic Slide Reel** | Rapid-fire typography/poster montage with crisp text | Batch branded stills + `scripts/slide_reel_assemble.py` |

## Installation

### Install as an Agent Skill (Antigravity / Codex / Claude Code / Cursor)

```bash
# Option A: Clone directly into your global skills directory
git clone https://github.com/neoedon/ai-video-replication.git ~/.agents/skills/ai-video-replication

# For Antigravity (optional symlink into ~/.gemini/config/skills/)
mkdir -p ~/.gemini/config/skills
ln -s ~/.agents/skills/ai-video-replication ~/.gemini/config/skills/ai-video-replication
```

### Quick Test of Bundled Scripts

```bash
# 1. Pre-flight breakdown & 720p normalization
python3 scripts/prep_reference.py ./source.mp4 --out-dir ./work --max-duration 15

# 2. Zero-NLE side-by-side comparison
python3 scripts/ffmpeg_compare.py ./work/ref_720p.mp4 ./work/replicated.mp4 -o ./output/compare.mp4

# 3. Export multi-case comparison to DaVinci Resolve Free (FCPXML 1.9 + Lua)
python3 scripts/davinci_build.py --config ./cases.json --out-dir ./davinci_export
```

## License

MIT
