"""Prompts Wrapped: builds your Claude Code year in review in a folder and opens it in the browser.

Everything is computed on your machine from your local sessions (~/.claude/projects).
Only aggregate numbers are stored; no message text, paths or project names.

Usage:
  python3 -I build.py [--year 2026] [--lang en|es|pt|fr] [--theme orange|jade|sunset|ocean|grape|graphite]
                      [--name Ana] [--chats auto|PATH.zip] [--no-cost] [--video] [--no-open]
  python3 -I build.py --check-deps     check what the video and PNG card need
  python3 -I build.py --find-chats     look for the claude.ai data export in Downloads
"""
import argparse
import datetime as dt
import pathlib
import shutil
import subprocess
import sys
import webbrowser
import zipfile

# Windows consoles default to a legacy code page; keep symbols like ≈ and · from crashing output.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import stats  # noqa: E402

LANGS = ("en", "es", "pt", "fr")
THEMES = ("orange", "jade", "sunset", "ocean", "grape", "graphite")


def find_chats():
    """Return the newest zip in Downloads that contains conversations.json, or None."""
    dl = pathlib.Path.home() / "Downloads"
    if not dl.is_dir():
        return None
    cands = sorted([*dl.glob("conversations*.zip"), *dl.glob("data-*.zip"), *dl.glob("claude*.zip")],
                   key=lambda f: f.stat().st_mtime, reverse=True)
    for f in cands:
        try:
            with zipfile.ZipFile(f) as z:
                if any(n.endswith("conversations.json") for n in z.namelist()):
                    return f
        except (zipfile.BadZipFile, OSError):
            continue
    return None


def check_deps():
    """Print what is present and what is missing for the video and PNG. Exit code 0 if all is there."""
    ok = True
    print(f"python: OK ({sys.version.split()[0]})")
    ff = shutil.which("ffmpeg")
    print(f"ffmpeg: {'OK' if ff else 'MISSING'}")
    ok &= bool(ff)
    try:
        import playwright  # noqa: F401
        pw = True
    except ImportError:
        pw = False
    print(f"playwright: {'OK' if pw else 'MISSING'}")
    ok &= pw
    if pw:
        r = subprocess.run([sys.executable, "-c",
                            "from playwright.sync_api import sync_playwright as s\n"
                            "with s() as p:\n"
                            "  try: b = p.chromium.launch(channel='chrome')\n"
                            "  except Exception: b = p.chromium.launch()\n"
                            "  b.close()"],
                           capture_output=True, timeout=120)
        print(f"browser: {'OK' if r.returncode == 0 else 'MISSING'}")
        ok &= r.returncode == 0
    if not ok:
        py = pathlib.Path(sys.executable).name
        print("To install what is missing:")
        if not ff:
            print("  ffmpeg  macOS: brew install ffmpeg | Windows: winget install Gyan.FFmpeg | Linux: sudo apt install ffmpeg")
        if not pw:
            print(f"  playwright: {py} -m pip install --user playwright")
        print(f"  browser: {py} -m playwright install chromium")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int, default=dt.date.today().year)
    ap.add_argument("--lang", choices=LANGS, help="story language (default: the browser's)")
    ap.add_argument("--theme", choices=THEMES, default="orange", help="color palette")
    ap.add_argument("--name", help="name for the greeting (optional)")
    ap.add_argument("--chats", help="'auto' or path to the claude.ai data export zip (optional)")
    ap.add_argument("--no-cost", action="store_true", help="hide the API-price equivalent cost")
    ap.add_argument("--out", help="output folder (default ~/prompts-wrapped/YEAR)")
    ap.add_argument("--video", action="store_true", help="also export video.mp4 and card.png")
    ap.add_argument("--no-open", action="store_true", help="do not open the browser")
    ap.add_argument("--check-deps", action="store_true", help="check video dependencies and exit")
    ap.add_argument("--find-chats", action="store_true", help="look for the claude.ai export and exit")
    a = ap.parse_args()

    if a.check_deps:
        sys.exit(check_deps())
    if a.find_chats:
        f = find_chats()
        print(f"chats: {f}" if f else "chats: NOT FOUND in ~/Downloads")
        sys.exit(0 if f else 1)

    chats = a.chats
    if chats == "auto":
        chats = find_chats()
        if not chats:
            print("Note: claude.ai export not found in ~/Downloads; continuing without chats.")

    out = pathlib.Path(a.out).expanduser() if a.out else pathlib.Path.home() / "prompts-wrapped" / str(a.year)
    data = stats.collect(a.year, a.name)
    if a.lang:
        data["lang"] = a.lang
    data["showCost"] = not a.no_cost
    data["theme"] = a.theme
    stats.write(data, out)
    shutil.copy(HERE.parent / "web" / "index.html", out / "index.html")
    if chats:
        r = subprocess.run([sys.executable, "-I", str(HERE / "chats.py"), str(chats), "--out", str(out)],
                           stdout=subprocess.DEVNULL)
        print("claude.ai chats: added." if r.returncode == 0
              else "Note: could not read the claude.ai export; continuing without chats.")

    s = data
    print(f"Prompts Wrapped {a.year}")
    print(f"  {s['prompts']:,} messages · {s['sessions']} sessions · {s['projects']} projects")
    print(f"  {s['activeHours']} active hours · {s['longestStreak']}-day streak · level {s['level']}")
    cost = "" if a.no_cost else f" (≈ US${s['costUSD']:,} at API prices)"
    print(f"  {s['tokens']['total'] / 1e6:,.0f} million tokens{cost}")
    print(f"  since {s['since']} (Claude Code only keeps recent sessions)")
    print(f"Folder: {out}")

    if a.video:
        r = subprocess.run([sys.executable, str(HERE / "render.py"), str(out)])
        if r.returncode:
            print("Could not export the video; the browser story is ready anyway.")
    if not a.no_open:
        ok = webbrowser.open((out / "index.html").as_uri())
        print("Opened in your browser." if ok else f"Open {out / 'index.html'} in your browser.")


if __name__ == "__main__":
    main()
