# Prompting Playbook & 5-Route CLI Templates

## Prompting Iron Rules

1. **Timeline Prompting**: Always map exact timestamps (`0.00-0.90s`, `0.90-1.80s`, ..., `13.50-17.00s`) describing shot composition, camera movement, transitions, and on-screen typography.
2. **Positive Texture Lock + Negative Anti-CGI Guard**:
   - Analog / editorial film look:
     - Positive: `16mm film grain, dust, gate weave, chromatic halation, distressed ink bleed, tactile archival paper`
     - Negative: `NEVER smooth or glossy CGI, no generic 3D icons, no subtitles or UI chrome`
   - Indie cinema / commercial look:
     - Positive: `35mm Kodak Portra film, warm natural sunlight, soft window-blind shadows, organic film grain, shallow depth of field`
     - Negative: `no sterile studio lighting, no plastic skin, no watermarks or floating UI overlays`
3. **IP & Moderation Hygiene**:
   - Never write `"replace CompetitorBrand with TargetBrand"` — describe `TargetBrand` positively from scratch.
   - Avoid safety-filter triggers (`armed`, `weapon`, `explosion`, `blood`, etc.).

---

## Route 1: Material / Lighting Restyle (`seedance_2_5 --mode video_edit`)

Best when framing, camera motion, and product silhouettes stay identical, and there are no competitor logos/watermarks to erase.

```bash
higgsfield generate create seedance_2_5 \
  --mode video_edit \
  --video-references ./work/ref_720p.mp4 \
  --aspect_ratio 3:4 \
  --resolution 720p \
  --duration 15 \
  --generate_audio true \
  --prompt "Replicate the exact framing, split-screens, and motion of the reference video, restyling the environment into a dark luxury titanium-gold optics lab with brushed champagne-titanium product finish and dark slate desk." \
  --wait --wait-timeout 15m --json > ./work/job_video_edit.json
```

---

## Route 2: Commercial / Title-Sequence Reskin (`ad_multiplier_v2 --mode recreate`)

Default first choice for ads and title sequences where edit rhythm and music stay intact while text, credits, and brand identity change completely.

```bash
higgsfield generate create ad_multiplier_v2 \
  --mode recreate \
  --video-references ./work/ref_720p.mp4 \
  --resolution 720p \
  --prompt "Recreate the exact shot structure, timing, and transitions of the reference video, transforming the color palette into cool sapphire and silver. Replace all original text credits with clean minimalist serif text: 'Produced by Acme Studio', 'Design by Jane Doe', 'Sound by Acme Lab'. Keep organic film grain and clean plate with zero extra text." \
  --wait --wait-timeout 15m --json > ./work/job_admult.json
```

- To insert your own product photo, append `--image-references ./my_product.png`.
- If the job returns `ip_detected` (0 credits charged), fall back immediately to **Route 3** or **Route 4**.

---

## Route 3: Timeline-Scripted Brand Film Rebuild (`seedance_2_5 --mode omni_reference`)

Use for complex fast-cut concept films, full typography/end-card rewrites, or as a fallback when `ad_multiplier_v2` triggers `ip_detected`.

```bash
higgsfield generate create seedance_2_5 \
  --mode omni_reference \
  --video-references ./work/ref_720p.mp4 \
  --aspect_ratio 16:9 \
  --resolution 720p \
  --duration 17 \
  --generate_audio true \
  --prompt "Create a complete 17-second, 16:9 raw analog-editorial brand film for ACME AI following the exact cut rhythm and texture of the reference. Heavy 16mm film grain, chromatic halation, distressed ink bleed, NEVER smooth CGI.
Timeline:
0.00-0.90s: Deep sapphire-cobalt stippled ink particles flowing across warm archival paper.
0.90-1.80s: Hard cut to gritty handheld sweep through a stark white concrete hall.
2.80-3.80s: Charcoal textured paper with distressed glowing serif text '[ac·me·ai]' and amber halation.
...
13.50-17.00s: Pure black minimalist end card with distressed white serif 'ACME' and 'ACME LISTENS'.
Audio: pulsing analog synth bass, tape hiss, splice impacts, confident female voiceover." \
  --wait --wait-timeout 15m --json > ./work/job_omni.json
```

---

## Route 4: Zero-Clone Multi-Image Commercial Reshoot

When replicating a narrative commercial with human actors and hero products, feeding only the reference video often causes original faces or products to bleed through. Split into two stages:

1. **Stage A — Generate Brand Reference Stills**:
   Generate 2–3 consistent hero stills (e.g., `lead_cast.png` showing your brand's actor/wardrobe/setting and `hero_product.png` showing your exact product) using your preferred image model (Higgsfield image generation / Nano Banana Pro / Flux).
2. **Stage B — Drive `seedance_2_5` with Multi-Image References**:
   - **Cadence-guided reshoot**: Pass `--video-references ./work/ref_720p.mp4` AND `--image-references ./refs/lead_cast.png ./refs/hero_product.png`, explicitly instructing the model to keep shot cadence and lighting mood while completely replacing cast, product, setting, and on-screen copy with the reference images.
   - **Pure zero-clone reshoot** (if video reference still causes IP bleed or triggers `ip_detected`): Omit `--video-references`, pass only `--image-references ./refs/lead_cast.png ./refs/hero_product.png`, and transfer the reference's exact beat-by-beat camera choreography via a detailed **Timeline Prompt**.

---

## Route 5: Frame-Accurate Kinetic Slide / Match-Cut Reel

For ultra-fast montage reels (e.g., 10–20 hard-cut posters, editorial layouts, or typography cards in 5–8 seconds), video-to-video models frequently warp small typography or miss sub-second beat cuts. Use a still-first pipeline instead:

1. **Detect exact cut timestamps**: Extract frames at high FPS (e.g. `4–10 fps`) or run `ffmpeg` scene detection (`select='gt(scene,0.35)'`) to build a JSON manifest of each slide's start/end duration.
2. **Build a contact sheet**: Inspect all unique slides side-by-side to map visual hierarchy, color rhythm, and copy structure.
3. **Batch-generate branded slides**: Generate matching high-resolution stills (`S01.png`, `S02.png`, ...) with your brand's typography, palette, and product visuals.
4. **Assemble exact frame-accurate reel + original audio**:
   ```bash
   python3 scripts/slide_reel_assemble.py \
     --manifest ./work/slides_manifest.json \
     --audio-from ./source.mp4 \
     --out ./output/brand_reel.mp4 \
     --width 1080 --height 1920 --fps 30
   ```
5. Run `scripts/ffmpeg_compare.py` or `scripts/editroom_compare.py` to verify beat-for-beat match against the original reel.

---

## Downloading Results

After any Higgsfield job completes:

```bash
# Inspect job history if needed
higgsfield generate list

# Download result_url from job.json
RESULT_URL=$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); d=d[0] if isinstance(d,list) else d; print(d.get('result_url') or d.get('results',[{}])[0].get('url',''))" ./work/job.json)
curl -fsSL "$RESULT_URL" -o ./work/replicated.mp4
```
