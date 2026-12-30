---
name: ultimate-stickman-studio
description: Complete portable 9:16 silent stickman Short production studio (works in Claude AI, Claude Code, ChatGPT, Cursor, Windsurf, and Gemini). Combines 3D PBR Three.js environments with crisp 2D cel-shaded stickman characters, bundled SimplyAnimatedVisuals reference packs (50 Pro Keyframes, 30 Transparent Stickman PNGs, 20 Environment Textures), offline Three.js bundle, deterministic Playwright + FFmpeg rendering, 6-frame visual QA audit, and scene-by-scene approval.
---
# Ultimate Stickman Studio (Universal Portable Skill)

Direct, audit, and render studio-grade silent 9:16 vertical stickman Shorts (`1080x1920`, `30 FPS`, H.264 High Level 4.1 `yuv420p`, `+faststart`, silent for CapCut SFX/music) using a hybrid architecture: **3D PBR Three.js environments + crisp high-DPI 2D cel-shaded stickman characters on 3D Z-depth planes**.

## Bundled Reference Packs & Tools in This Repo

- `assets/SimplyAnimatedVisuals_50_Pro_Animator_Pack/` - 50 Pro Animator Keyframe Actions (`448x448 RGBA`, `24 FPS`, 24 frames/action = 1,200 lossless PNG frames) in 3 true-alpha formats: `01_Transparent_GIFs/`, `02_Transparent_WebM_Alpha/`, and `03_PNG_Sequences/` (built with Richard Williams Contact/Down/Passing/Up + Cyclic Catmull-Rom Spline + Strict Anatomical FK Clamps + Ground Lock).
- `assets/stickman_png_pack/` - 30 transparent PNG stickman poses, outfits, mindset auras, and modular rig parts.
- `assets/texture_pack/` - 20 environment, floor, wall, sky, and atmospheric overlay textures.
- `assets/three_bundle.js` - Offline Three.js + EffectComposer + RenderPass + UnrealBloomPass + OutputPass (zero CDN needed).
- `assets/stickman_blender_rig.glb` - 3D GLB stickman rig asset.
- `references/asset_catalog.md` - Complete file index of all bundled assets.
- `scripts/render_pipeline.py` - Universal CLI renderer supporting `audit`, `full`, and `stitch`.

## Step 0: Interactive Kickoff (ALWAYS START HERE)

Whenever this skill is loaded and the user has NOT yet provided a story idea or reference video link, IMMEDIATELY ask them in their language before writing any code:

1. **Story or Reference Link**: Ask what story/topic they want to animate, OR invite them to paste a YouTube/video link (or upload a reference video) so you can extract the exact story, scene timings, colors, camera angles, and animations directly from it.
2. **Confirm Default Specs**: Silent `1080x1920`, `30 FPS`, mobile-compatible H.264 MP4 (no watermark, ready for CapCut audio/music), built **scene-by-scene** with user approval after every scene.

## Step 1: Story Extraction & Scene-by-Scene Analysis

1. **From a Reference Video / Link**:
   - Inspect key frames at 2-3 FPS (using built-in video viewer or `ffmpeg` frame extraction).
   - Build a timestamped scene cut table (`start`, `end`, `duration`, `frames @ 30 FPS`).
2. **From an Original Story Idea**:
   - Structure 4 to 6 punchy visual scenes (`3.5s` to `14.5s` each, total `35s` to `55s`) with a clear visual hook, contrast/escalation, and strong payoff.
3. **Mandatory Pre-Build Scene Analysis (Wait for User Approval Before Coding)**:
   Before coding ANY scene, present a concise breakdown:
   - **Camera & Movement**: Angle, perspective, static vs push-in vs whip-pan vs impact shake.
   - **Lighting & Hex Palette**: Key lights, rim lights, bloom accents, and exact Hex colors.
   - **3D Environment Objects & Spatial Map**: Every background/foreground 3D prop and texture from `assets/texture_pack/` or procedural CanvasTexture.
   - **2D Cast & Beat-by-Beat Animations**: Exact timeline (`0.0s` to `DURATION`) of every character and moving prop.

## Step 2: Hybrid 3D Environment + 2D Character Architecture

- **3D World (Three.js + Post-Processing)**:
  - Inject `assets/three_bundle.js` inline at `<!-- THREE_BUNDLE_INJECT -->`.
  - Destructure post-processing from `window.THREE_POST`:
    ```js
    const THREE = window.THREE;
    const { EffectComposer, RenderPass, UnrealBloomPass, OutputPass } = window.THREE_POST;
    ```
  - Always use modern color management: `renderer.outputColorSpace = THREE.SRGBColorSpace` and `tex.colorSpace = THREE.SRGBColorSpace`.
  - Build real 3D spatial depth (floors, walls, furniture, lighting fixtures, glowing neon/bloom accents, outdoor grass/mountains/dusk sky gradients, dynamic point lights).
- **2D Cel-Shaded Characters on 3D Z-Depth Planes**:
  - Draw crisp high-DPI (`512x640`) cel-shaded 2D stickmen with dark ink outlines (`#1A1D24`) and subtle shading onto offscreen canvases mapped to `THREE.PlaneGeometry` (`transparent: true, alphaTest: 0.02, depthWrite: true`), with a soft ground contact shadow circle beneath their feet.
  - Reference `assets/SimplyAnimatedVisuals_50_Pro_Animator_Pack/` for shot composition and `assets/stickman_png_pack/` for silhouettes, outfits, and poses.
- **Deterministic Frame Stepping Contract**:
  - Every scene HTML MUST expose `window.renderAt(t)` and `window.DURATION` so Playwright steps deterministically at exact `t = frame / 30.0`.
  - Include a Play/Pause + timeline scrubber HUD automatically hidden in headless render mode (`body.headless`).

## Step 3: Non-Negotiable Physics, Anatomy & Framing Rules (Battle-Tested)

1. **Zero Floating Heads**:
   - Seat every head directly on the shoulders (`headDist = headR + 2`) and draw a solid outlined neck connector bridging `(shX, shY + 6)` to `(headX, headY + headR * 0.55)` at every lean angle.
2. **Zero Floating Hats & Props**:
   - Draw hats and caps with a **curved concave base brim** (`quadraticCurveTo(0, 9, 26, -3)`) seated deep onto the crown (`headY - headR * 0.72` for bare heads; `headY - (headR + 10) * 0.78` for hoodies).
   - During prop transfers (hats, trophies, exam papers, objects), physically move the character within arm reach and lock the prop directly to `handEnd` so it never floats in midair.
3. **Zero Air-Gap IK (Pull-Ups, Bars, Push-Ups, Surface Contact)**:
   - Before rendering contact-constrained motion, verify `hypot(dx, dy) <= l1 + l2` across the entire cycle and draw explicit gripping hands locked directly onto the target bar or surface coordinate.
4. **9:16 Portrait Framing Math**:
   - Compute horizontal half-width `z_dist * tan(fov / 2) * (9 / 16)` before placing characters, overhead labels, or props near screen edges so zero text or limbs clip off-screen.
5. **Soft Feathered VFX & Bloom Restraint**:
   - Use soft radial-gradient `THREE.Sprite` billboards for smoke, fog, and light cones (never hard-edged `SphereGeometry` circles).
   - Keep `UnrealBloomPass` threshold high (`0.88` to `0.96`) so neon, lamps, and fire glow without washing out white papers or labels.

## Step 4: Mandatory 6-Frame Visual Audit Gate

NEVER run a full 30 FPS render blind:

1. Run `python3 scripts/render_pipeline.py audit <scene.html> <audit_sheet.png> <duration>` to capture 6 key timestamps into a `3x2` contact sheet.
2. Visually inspect the contact sheet image.
3. Check for floating heads, floating hats/props, IK hand gaps, clipped labels, hard smoke edges, or dim lighting. Fix and re-audit until every panel is clean.

## Step 5: Full Silent MP4 Render, `ffprobe` Verification & Final Stitch

1. Run `python3 scripts/render_pipeline.py full <scene.html> <output_scene.mp4> <duration>` (headless Chrome SwiftShader WebGL piping `540x960` JPEGs to FFmpeg `scale=1080:1920:flags=lanczos`, `libx264`, `-profile:v high -level:v 4.1 -pix_fmt yuv420p -crf 17 -movflags +faststart -an`).
2. Verify every clip with `ffprobe` (exact `1080x1920`, `30/1` FPS, `yuv420p`, `High`, `level 41`, exact `nb_frames` and `duration`, zero audio stream).
3. Deliver both the silent MP4 and interactive HTML preview and wait for user approval before starting the next scene.
4. Once all scenes are approved, run `python3 scripts/render_pipeline.py stitch <master_short.mp4> <scene1.mp4> <scene2.mp4> ...` to assemble the final master silent Short!
