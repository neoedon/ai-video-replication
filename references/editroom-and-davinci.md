# Editroom MCP & DaVinci Resolve Free Guide

## Standard Editroom MCP Prompt (Multi-Case or Single-Case)

Send this pattern directly to an agent connected to the `editroom` MCP server:

```text
Use editroom MCP to assemble a side-by-side comparison timeline:
1. Set sequence to 1920x1080 @ 25fps. If there are multiple cases, place them sequentially end-to-end (never stacked at t=0).
2. Import original clips to V1 (left) and replicated clips to V2 (right), strictly duration-matched. Mute A2 to prevent dual-track audio echo.
3. Apply layout transforms:
   - Vertical 3:4 clips: scale=0.96, x=-0.215 (V1) / x=+0.215 (V2)
   - Landscape 16:9 or 21:9 clips: scale=0.49, x=-0.25 (V1) / x=+0.25 (V2), y=0.03
4. Add left/right top title cards on V3/V4 and immediately reposition them via set_title_style (x=0.25 left, x=0.75 right, y=0.06, size=28-36) so they never overlap subjects. Add colored markers at each case start.
5. Call get_frame at 2-3 key cut timestamps to verify alignment, text clarity, and zero clipping before exporting high-quality H.264 MP4.
```

## 5 Battle-Tested Editroom Pitfalls

1. **`add_title` defaults to dead center**: Always follow `add_title` immediately with `set_title_style(clip_id, x, y, size, color, bold)` to move text into the top safe area.
2. **Long titles clip at frame edges**: Center left labels at `x=0.25` and right labels at `x=0.75`, keeping font size between `28` and `36` on a 1080p canvas.
3. **Dual-track audio echo**: Mute `A2` (`set_track(track="A2", muted=true)` or `set_audio(clip_id, gain_db=-60)`) so reviewers hear the original `A1` rhythm first; toggle `A1`/`A2` only when auditioning AI-generated audio.
4. **Never stack multiple cases vertically**: Place all originals sequentially on `V1` and all replications sequentially on `V2` (e.g., `0-15s`, `15-32s`, `32-47s`) separated by colored markers, rather than piling cases onto `V5/V6` starting at `0s`.
5. **Never skip `get_frame` visual QA**: Inspecting 2–3 frames takes seconds and immediately catches edge-clipped titles, uneven margins, or residual competitor watermarks before rendering.

---

## DaVinci Resolve Free Handoff

When a project needs professional color grading, Fusion compositing, or commercial delivery in **DaVinci Resolve Free (18–21+)**:

1. Create a `cases.json` manifest:
   ```json
   [
     {
       "name": "Case 1: Product Restyle",
       "note": "Seedance 2.5 video_edit 3:4",
       "color": "Yellow",
       "original": "./work/case1_orig.mp4",
       "replicated": "./work/case1_repl.mp4",
       "left_label": "Original",
       "right_label": "AI Replicated",
       "max_duration": 15.0
     }
   ]
   ```
2. Generate both FCPXML 1.9 and Lua manifest:
   ```bash
   python3 scripts/davinci_build.py --config cases.json --out-dir ./davinci_export --name V2V_Comparison_Showreel
   ```
3. Open DaVinci Resolve Free and import via either:
   - `File -> Import -> Timeline...` -> select `davinci_export/davinci_v2v_comparison.fcpxml` (zero setup, preserves side-by-side transforms, `-96dB` muted right track, and markers), or
   - Run the generated `davinci_v2v_plan.lua` manifest via DaVinci Resolve's Workspace Scripts.
