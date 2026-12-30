# Ultimate Stickman Studio

A clean, universal, AI-agnostic GitHub skill repository for creating silent **9:16 vertical stickman Shorts** (`1080x1920`, `30 FPS`, H.264 High L4.1 `yuv420p`, ready for CapCut SFX/music) using **3D PBR Three.js environments + crisp 2D cel-shaded stickman characters**.

Works out of the box with **Claude AI, Claude Code, ChatGPT, Cursor, Windsurf, Gemini, and local Python + Playwright + FFmpeg**.

## Included Reference Packs & Files (Zero Demo Videos)

- `SKILL.md` / `CLAUDE.md` / `AGENTS.md` / `.cursorrules` - Universal AI studio instructions (asks for story idea or video link first, enforces scene-by-scene approval, zero-gap anatomy/IK/hat rules, and 6-frame visual QA).
- `assets/SimplyAnimatedVisuals_50_Pro_Animator_Pack/` - **50 Pro Animator Actions** (`448x448 RGBA`, `24 FPS`, 24 frames/action = 1,200 lossless PNG frames) in `01_Transparent_GIFs/`, `02_Transparent_WebM_Alpha/`, and `03_PNG_Sequences/`.
- `assets/stickman_png_pack/` - **31 files** from `SimplyAnimatedVisuals_Stickman_PNG_Pack`.
- `assets/texture_pack/` - **21 files** from `SimplyAnimatedVisuals_Texture_Pack`.
- `assets/three_bundle.js` - Offline Three.js + EffectComposer + RenderPass + UnrealBloomPass + OutputPass bundle.
- `assets/stickman_blender_rig.glb` - 3D GLB stickman rig asset.
- `references/asset_catalog.md` - Complete manifest of all bundled packs.
- `scripts/render_pipeline.py` - Deterministic CLI Playwright + FFmpeg renderer (`audit`, `full`, `stitch`).

## Quick Start

```bash
pip install -r requirements.txt
playwright install chromium

# 1. 6-frame visual QA audit
python3 scripts/render_pipeline.py audit my_scene.html audit.png 5.0

# 2. Render 1080x1920 30 FPS silent H.264 MP4
python3 scripts/render_pipeline.py full my_scene.html my_scene.mp4 5.0

# 3. Stitch approved scenes into final Short
python3 scripts/render_pipeline.py stitch master_short.mp4 scene1.mp4 scene2.mp4 scene3.mp4
```
