"""
Ultimate Stickman Studio - Portable CLI Renderer (Playwright + FFmpeg)
Works in Claude Code, Gemini Sandbox, Linux, macOS, and Windows (adjust CHROME_PATH if needed).

Usage:
  python3 render_pipeline.py audit  <template.html> <audit_sheet.png> <duration> [three_bundle.js]
  python3 render_pipeline.py full   <template.html> <output.mp4>      <duration> [three_bundle.js]
  python3 render_pipeline.py stitch <master.mp4>    <scene1.mp4> <scene2.mp4> ...
"""
import os
import sys
import shutil
import subprocess
from io import BytesIO
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

DEFAULT_BUNDLE = os.path.join(os.path.dirname(__file__), "..", "assets", "three_bundle.js")
CHROME_CANDIDATES = [
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]
CHROME_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-webgl",
    "--ignore-gpu-blocklist",
    "--no-sandbox",
    "--disable-dev-shm-usage",
]


def find_chrome():
    for c in CHROME_CANDIDATES:
        if os.path.exists(c):
            return c
    return shutil.which("google-chrome") or shutil.which("chromium") or None


def build_standalone_html(template_path, bundle_path, out_html_path=None):
    with open(bundle_path, "r", encoding="utf-8") as f:
        bundle = f.read()
    with open(template_path, "r", encoding="utf-8") as f:
        tpl = f.read()
    html = tpl.replace("<!-- THREE_BUNDLE_INJECT -->", f"<script>\n{bundle}\n</script>")
    if out_html_path:
        with open(out_html_path, "w", encoding="utf-8") as f:
            f.write(html)
    return html


def launch_browser(p):
    chrome = find_chrome()
    kwargs = {"headless": True, "args": CHROME_ARGS}
    if chrome:
        kwargs["executable_path"] = chrome
    return p.chromium.launch(**kwargs)


def run_audit(html, audit_png_path, duration):
    times = [round(duration * frac, 2) for frac in (0.05, 0.22, 0.42, 0.60, 0.78, 0.94)]
    imgs = []
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": 540, "height": 960})
        page.add_init_script("window.__HEADLESS__ = true;")
        page.set_content(html, wait_until="load")
        page.wait_for_function("typeof window.renderAt === 'function'")
        for t in times:
            page.evaluate(f"window.renderAt({t})")
            raw = page.screenshot(type="png")
            im = Image.open(BytesIO(raw)).convert("RGB")
            draw = ImageDraw.Draw(im)
            draw.rectangle([8, 8, 165, 42], fill=(0, 0, 0))
            draw.text((16, 16), f"t = {t:.2f}s", fill=(255, 255, 255))
            imgs.append(im.resize((270, 480), Image.LANCZOS))
        browser.close()

    sheet = Image.new("RGB", (270 * 3, 480 * 2), (20, 20, 24))
    for i, im in enumerate(imgs):
        sheet.paste(im, ((i % 3) * 270, (i // 3) * 480))
    sheet.save(audit_png_path)
    print(f"Saved 6-frame audit sheet -> {audit_png_path}")


def run_full(html, out_mp4_path, duration, fps=30):
    total_frames = int(round(duration * fps))
    cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "-",
        "-vf", "scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1",
        "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart", "-an",
        out_mp4_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": 540, "height": 960})
        page.add_init_script("window.__HEADLESS__ = true;")
        page.set_content(html, wait_until="load")
        page.wait_for_function("typeof window.renderAt === 'function'")
        for frame in range(total_frames):
            t = frame / fps
            page.evaluate(f"window.renderAt({t:.6f})")
            proc.stdin.write(page.screenshot(type="jpeg", quality=93))
        browser.close()
    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed ({rc}): {stderr}")
    print(f"Rendered {total_frames} frames ({duration:.2f}s @ {fps} FPS) -> {out_mp4_path}")


def stitch_scenes(mp4_list, master_mp4_path):
    list_txt = master_mp4_path + ".concat.txt"
    with open(list_txt, "w", encoding="utf-8") as f:
        for path in mp4_list:
            f.write(f"file '{os.path.abspath(path)}'\n")
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt,
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1",
        "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart", "-an",
        master_mp4_path,
    ]
    subprocess.run(cmd, check=True)
    os.remove(list_txt)
    print(f"Stitched {len(mp4_list)} scenes -> {master_mp4_path}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    mode = sys.argv[1]
    if mode in ("audit", "full"):
        tpl, out_path, dur = sys.argv[2], sys.argv[3], float(sys.argv[4])
        bundle = sys.argv[5] if len(sys.argv) > 5 else DEFAULT_BUNDLE
        html_out = os.path.splitext(out_path)[0] + "_preview.html" if mode == "full" else None
        html = build_standalone_html(tpl, bundle, html_out)
        if mode == "audit":
            run_audit(html, out_path, dur)
        else:
            run_full(html, out_path, dur)
    elif mode == "stitch":
        stitch_scenes(sys.argv[3:], sys.argv[2])
    else:
        print("Unknown mode:", mode)
        sys.exit(1)
