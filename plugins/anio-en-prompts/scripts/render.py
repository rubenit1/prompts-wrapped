"""Opcional: exporta tu historia como video vertical MP4 (con música original) y la tarjeta como PNG.

Necesita: ffmpeg y Playwright para Python con Chrome o Chromium
(pip install playwright && playwright install chromium).
Uso: python3 render.py CARPETA_DEL_WRAPPED
"""
import pathlib
import shutil
import subprocess
import sys

FPS = 30
HERE = pathlib.Path(__file__).parent


def launch(p):
    for kw in ({"channel": "chrome"}, {}):
        try:
            return p.chromium.launch(headless=True, **kw)
        except Exception:
            continue
    sys.exit("No encontré Chrome ni Chromium. Instala uno con: playwright install chromium")


def main():
    out = pathlib.Path(sys.argv[1]).resolve()
    if not shutil.which("ffmpeg"):
        sys.exit("Falta ffmpeg. En Mac: brew install ffmpeg · En Windows: winget install ffmpeg")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Falta Playwright. Instálalo con: pip install playwright && playwright install chromium")

    page_url = (out / "index.html").as_uri() + "?render"
    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": 432, "height": 768}, device_scale_factor=2.5)
        page.goto(page_url)
        page.wait_for_function("typeof window.renderFrame === 'function'")
        page.evaluate("document.fonts.ready")
        durs = page.evaluate("window.SLIDE_SECS")
        stage = page.locator("#stage")

        # Tarjeta final en PNG
        last = len(durs) - 1
        page.evaluate(f"window.renderFrame({last}, 5, {durs[last]})")
        (out / "tarjeta.png").write_bytes(stage.screenshot(type="png"))
        print("listo: tarjeta.png", flush=True)

        # Música original para la duración exacta
        total = sum(durs)
        music = out / "musica.wav"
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
        sys.exit("ffmpeg falló al crear el video.")
    print(f"listo: video.mp4 ({total:.0f} s)")


if __name__ == "__main__":
    main()
