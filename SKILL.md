---
name: ai-video-replication
description: Universal end-to-end AI Video-to-Video (V2V) replication workflow: pre-flight reference breakdown, 5-route replication strategy (restyle, ad reskin, timeline-scripted rebuild, zero-clone multi-image reshoot, and frame-accurate kinetic slide reels), automated side-by-side comparison QA (cross-platform ffmpeg, Editroom MCP, and DaVinci Resolve FCPXML/Lua export). Defaults to Higgsfield CLI for cloud generation while supporting any V2V/I2V/image-gen backend. Use when replicating or adapting reference ads, brand films, title sequences, or viral short videos, comparing original vs. AI outputs side-by-side, or building an automated V2V pipeline.
---

# AI Video-to-Video Replication (`ai-video-replication`)

A **general-purpose, industrialized pipeline** for turning any reference video (product ad, brand film, title sequence, narrative commercial, or rapid-cut montage) into a brand-new replicated video with automated side-by-side QA and NLE delivery:

```
Reference Video -> 1. Pre-flight Breakdown -> 2. Route Selection & Prompting -> 3. Generation (Pluggable Backend) -> 4. Side-by-Side Assembly & QA -> 5. Delivery / NLE
```

## Prerequisites & Pluggable Stack

- **Required (Cross-Platform)**: `ffmpeg` / `ffprobe` and `python3` (stdlib only — zero pip dependencies for all bundled scripts).
- **Generation Backend (Pluggable)**: Reference CLI templates use **Higgsfield CLI** (`@higgsfield/cli`, aggregating Seedance 2.5, Ad Multiplier v2, Kling, Veo, etc.), but the 5-route methodology, Timeline Prompting, and pre/post scripts work identically with any V2V / I2V / image-generation backend (Runway, Kling, Veo, Seedance, Flux, etc.).
- **Assembly & QA (Pick Any)**:
  - **Zero-NLE (Cross-Platform)**: `scripts/ffmpeg_compare.py` (2-second side-by-side MP4).
  - **Automated Timeline (macOS Apple Silicon)**: **Editroom** (`editroom` MCP server) for multi-track editing, top labels, markers, and `get_frame` visual QA.
  - **Pro Finishing (Cross-Platform)**: **DaVinci Resolve Free** via `scripts/davinci_build.py` (FCPXML 1.9 + Lua).
- First-time environment setup? Read [references/setup.md](references/setup.md).

---

## Step 1: Pre-Flight Inspection & Normalization (Mandatory)

Never feed raw 4K HEVC or 60s+ videos straight into a V2V model. Run the bundled prep script first:

```bash
python3 scripts/prep_reference.py <source.mp4> --out-dir ./work --max-duration 15 --fps-extract 0.5
```

This script:
1. Probes exact resolution, aspect ratio, FPS, duration, and audio stream via `ffprobe`.
2. Extracts keyframe stills (`frames/f_*.jpg`) so the agent can visually inspect shot cuts, typography, logos, and color grade before prompting.
3. Transcodes a clean 720p H.264 (`yuv420p`, AAC 128k) reference clip (`ref_720p.mp4`) capped to 15–17s for reliable uploads and fast iteration.

Inspect the extracted keyframes before selecting a route.

---

## Step 2: Select the Replication Route (5-Route Decision Matrix)

Choose the route based on how much of the original video must change:

| Route | Goal | Engine / Mode | Cut Fidelity | Text / Logo Removal | Typical Cost (720p) | Best For & Pitfalls |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Material / Lighting Restyle** | Keep framing, motion & silhouette; swap materials, lighting, palette | `seedance_2_5` `--mode video_edit` | ★★★★★ | ★☆☆☆☆ (original text/watermarks remain) | ~7.6 cr/s (~114 cr / 15s) | Product/studio restyling. **Never use on clips with big competitor logos/watermarks** unless trimmed out first. |
| **2. Commercial / Title Reskin** | Keep edit rhythm & music; swap copy, credits, brand, palette | `ad_multiplier_v2` `--mode recreate` | ★★★★☆ | ★★★★★ (built-in clean plate) | ~7.0 cr/s (~105 cr / 15s) | **Default first try for ads & title sequences.** Auto-preserves music. May trigger `ip_detected` (0-credit auto-refund) on copyrighted film clips or major trademarks. |
| **3. Timeline-Scripted Brand Film Rebuild** | High-freedom restyle or fallback after `ip_detected`; full text/end-card rewrite | `seedance_2_5` `--mode omni_reference` | ★★★★☆ | ★★★★★ | ~7.0 cr/s (~119 cr / 17s) | **Requires second-by-second Timeline Prompting + texture locks.** Vague 3-sentence prompts degrade into glossy CGI. |
| **4. Zero-Clone Multi-Image Reshoot** | Keep shot cadence & mood with **100% original cast, product, and setting** | Pre-gen cast + hero product stills -> `seedance_2_5` (`--image-references`) | ★★★☆☆–★★★★☆ | ★★★★★ (zero original IP leakage) | Stills + ~7.0 cr/s | Narrative/lifestyle commercials where original actors or hero products must not bleed through. |
| **5. Frame-Accurate Kinetic Slide Reel** | Rapid-fire poster/typography/photo montage (e.g. 10–15 hard cuts in 5–8s) | Extract exact slide timestamps -> batch-generate branded stills -> `scripts/slide_reel_assemble.py` | ★★★★★ (exact frame timing) | ★★★★★ (pixel-clean typography) | Image gen only | Typography-heavy social reels where V2V warps small text. Exact beat-synced cut list + original audio. |

### Quick Rule of Thumb
- **Swap look only, no text changes** -> Route 1 (`video_edit`).
- **Keep rhythm + swap brand/copy** -> Route 2 (`ad_multiplier_v2`).
- **Hit `ip_detected` or need full concept rebuild** -> Route 3 (`omni_reference` + Timeline Prompt).
- **Must replace human cast & hero product cleanly** -> Route 4 (pre-generate cast/product refs first).
- **Rapid-cut poster/slide montage with crisp text** -> Route 5 (stills + frame-accurate assembly).

---

## Step 3: Prompting Rules & Generation

Follow these 3 non-negotiable prompting rules (full templates and Route 4/5 recipes in [references/prompting-and-routes.md](references/prompting-and-routes.md)):

1. **Timeline Prompting**: Break down every cut explicitly (`0.00-0.90s: ...`, `0.90-1.80s: ...`, `13.50-17.00s: ...`) with shot framing, camera movement, and exact on-screen text.
2. **Positive Texture Lock + Negative Anti-CGI Guard**:
   - Positive: e.g. `16mm film grain, dust, gate weave, chromatic halation, distressed ink bleed, tactile archival paper` (or `35mm Kodak Portra film, natural window light, shallow DOF`).
   - Negative: `NEVER smooth or glossy CGI, no generic 3D icons, no subtitles or UI chrome`.
3. **IP & Safety Hygiene**: Never mention the competitor's brand name in the prompt (describe the target brand positively instead). Avoid moderation triggers (`armed`, `explosion`, etc.).

Always submit with `--wait --wait-timeout 15m --json > job.json` (or run multiple jobs in parallel), then download `result_url` via `curl -fsSL <URL> -o replicated.mp4`. Check history anytime with `higgsfield generate list`.

---

## Step 4: Automated Side-by-Side Assembly & Visual QA

Choose the fastest QA/assembly path for the current stage:

### Option A: 2-Second Zero-NLE Quick Check (`ffmpeg`)
Use during rapid prompt iteration before opening any editor:
```bash
python3 scripts/ffmpeg_compare.py original.mp4 replicated.mp4 -o output/compare.mp4 --height 720
```

### Option B: Full Editroom MCP Timeline Assembly (Recommended for Review & Showreels)
Either run the bundled standalone MCP client for a single pair:
```bash
python3 scripts/editroom_compare.py original.mp4 replicated.mp4 \
  --left-label "Original" --right-label "AI Replicated" --name my_compare --out-dir ./output
```
Or drive the `editroom` MCP tools directly when assembling multi-case showreels:
1. `set_sequence(width=1920, height=1080, fps=25)`.
2. Place all originals sequentially on `V1` (left) and all replications sequentially on `V2` (right) — **never stack multiple cases at `t=0` on `V5/V6`**.
3. Apply layout transforms:
   - Vertical `3:4`: `scale=0.96, x=±0.215`
   - Landscape `16:9` / `21:9`: `scale=0.49, x=±0.25, y=0.03`
4. Mute right audio (`set_track(track="A2", muted=true)` or `set_audio(gain_db=-60)`) to prevent dual-track echo.
5. Add top labels with `add_title`, then **immediately** reposition with `set_title_style` (`x=0.25` left, `x=0.75` right, `y=0.06`, `size=28–36`) because `add_title` defaults to dead center.
6. Add colored timeline markers (`set_marker`) at each case boundary.
7. **Mandatory Visual QA**: Call `get_frame` at 2–3 key cut timestamps to verify sync, clean text/logo removal, no title clipping, and brand texture before calling `export`.

### Option C: DaVinci Resolve Free Handoff (Color / Commercial Finishing)
Create a `cases.json` manifest and run:
```bash
python3 scripts/davinci_build.py --config cases.json --out-dir ./davinci_export --name V2V_Showreel
```
Generates both `davinci_v2v_comparison.fcpxml` (`File -> Import -> Timeline...`) and `davinci_v2v_plan.lua`.

Detailed Editroom pitfalls and DaVinci workflow: [references/editroom-and-davinci.md](references/editroom-and-davinci.md).

---

## Step 5: QA Checklist & Iteration Loop

Inspect the exported side-by-side frames against 3 criteria before sign-off:
- [ ] **Cut Sync**: Hard cuts and motion beats align with the reference within 1–3 frames.
- [ ] **Clean Brand Replacement**: Zero residual competitor logos, watermarks, or garbled text.
- [ ] **Texture & Tone**: Matches target brand aesthetic (no plastic CGI sheen or mismatched color cast).

If any check fails: tighten the second-by-second timeline timestamps, add missing negative texture guards, or escalate from Route 1/2 -> Route 3/4/5.

---

## Additional Resources

- [references/setup.md](references/setup.md) — One-time macOS environment setup (Homebrew, Editroom MCP, Higgsfield CLI & Skills).
- [references/prompting-and-routes.md](references/prompting-and-routes.md) — Complete CLI templates for all 5 routes, Timeline Prompting examples, and Route 4/5 workflows.
- [references/editroom-and-davinci.md](references/editroom-and-davinci.md) — Editroom MCP pitfalls, transform presets, and DaVinci Resolve Free export guide.
