"""Optional: exports your story as a vertical MP4 video (with original music) and the card as a PNG.

Requires ffmpeg and Playwright for Python with Chrome or Chromium
(pip install playwright && playwright install chromium).
Usage: python3 render.py WRAPPED_FOLDER
"""
import pathlib
import shutil
import subprocess
import sys

# Windows consoles default to a legacy code page; keep symbols like ≈ and · from crashing output.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

FPS = 30
HERE = pathlib.Path(__file__).parent


def launch(p):
    for kw in ({"channel": "chrome"}, {}):
        try:
            return p.chromium.launch(headless=True, **kw)
        except Exception:
            continue
    sys.exit("Chrome or Chromium not found. Install one with: playwright install chromium")


def main():
    out = pathlib.Path(sys.argv[1]).resolve()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is missing. macOS: brew install ffmpeg · Windows: winget install Gyan.FFmpeg · Linux: sudo apt install ffmpeg")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is missing. Install it with: pip install playwright && playwright install chromium")

    page_url = (out / "index.html").as_uri() + "?render"
    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": 432, "height": 768}, device_scale_factor=2.5)
        page.goto(page_url)
        page.wait_for_function("typeof window.renderFrame === 'function'")
        page.evaluate("document.fonts.ready")
        durs = page.evaluate("window.SLIDE_SECS")
        stage = page.locator("#stage")

        # Final card as PNG
        last = len(durs) - 1
        page.evaluate(f"window.renderFrame({last}, 5, {durs[last]})")
        (out / "card.png").write_bytes(stage.screenshot(type="png"))
        print("done: card.png", flush=True)

        # Original music for the exact duration
        total = sum(durs)
        music = out / "music.wav"
        subprocess.run([sys.executable, "-I", str(HERE / "music.py"), f"{total + 1:.1f}", str(music)], check=True)

        cmd = ["ffmpeg", "-v", "error", "-y",
               "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
               "-i", str(music), "-map", "0:v", "-map", "1:a",
               "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-t", f"{total:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
               "-preset", "medium", "-movflags", "+faststart", str(out / "video.mp4")]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t0 = [sum(durs[:i]) for i in range(len(durs))]
        n = round(total * FPS)
        for f in range(n):
            t = f / FPS
            i = max(k for k in range(len(t0)) if t0[k] <= t + 1e-9)
            page.evaluate(f"window.renderFrame({i}, {t - t0[i]:.4f}, {durs[i]:.3f})")
            enc.stdin.write(stage.screenshot(type="jpeg", quality=92))
            if f % 300 == 0:
                print(f"video: {round(100 * f / n)}%", flush=True)
        browser.close()
    enc.stdin.close()
    enc.wait()
    music.unlink(missing_ok=True)
    if enc.returncode:
        sys.exit("ffmpeg failed to create the video.")
    print(f"done: video.mp4 ({total:.0f} s)")


if __name__ == "__main__":
    main()
