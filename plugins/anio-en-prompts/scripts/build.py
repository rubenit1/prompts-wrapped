"""Año en Prompts: arma tu resumen anual de Claude Code en una carpeta y lo abre en el navegador.

Todo se calcula en tu computadora con tus sesiones locales (~/.claude/projects).
Sólo se guardan números agregados; ningún texto de tus mensajes, rutas ni nombres de proyectos.

Uso:
  python3 -I build.py [--year 2026] [--lang es|en|pt|fr] [--theme jade|sunset|ocean|grape|graphite] [--name Ana]
                      [--chats auto|RUTA.zip] [--no-cost] [--video] [--no-open]
  python3 -I build.py --check-deps     revisa qué falta para el video y la tarjeta PNG
  python3 -I build.py --find-chats     busca la exportación de claude.ai en Descargas
"""
import argparse
import datetime as dt
import pathlib
import shutil
import subprocess
import sys
import webbrowser
import zipfile

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import stats  # noqa: E402

LANGS = ("es", "en", "pt", "fr")
THEMES = ("jade", "sunset", "ocean", "grape", "graphite")


def find_chats():
    """Devuelve el zip más reciente de Descargas que contenga conversations.json, o None."""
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
    """Imprime qué está y qué falta para exportar video y PNG. Código 0 si está todo."""
    ok = True
    print(f"python: OK ({sys.version.split()[0]})")
    ff = shutil.which("ffmpeg")
    print(f"ffmpeg: {'OK' if ff else 'FALTA'}")
    ok &= bool(ff)
    try:
        import playwright  # noqa: F401
        pw = True
    except ImportError:
        pw = False
    print(f"playwright: {'OK' if pw else 'FALTA'}")
    ok &= pw
    if pw:
        r = subprocess.run([sys.executable, "-c",
                            "from playwright.sync_api import sync_playwright as s\n"
                            "with s() as p:\n"
                            "  try: b = p.chromium.launch(channel='chrome')\n"
                            "  except Exception: b = p.chromium.launch()\n"
                            "  b.close()"],
                           capture_output=True, timeout=120)
        print(f"navegador: {'OK' if r.returncode == 0 else 'FALTA'}")
        ok &= r.returncode == 0
    if not ok:
        print("Para instalar lo que falta:")
        if not ff:
            print("  ffmpeg  macOS: brew install ffmpeg | Windows: winget install Gyan.FFmpeg | Linux: sudo apt install ffmpeg")
        if not pw:
            print(f"  playwright: {pathlib.Path(sys.executable).name} -m pip install --user playwright")
        print(f"  navegador: {pathlib.Path(sys.executable).name} -m playwright install chromium")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int, default=dt.date.today().year)
    ap.add_argument("--lang", choices=LANGS, help="idioma de la historia (por defecto, el del navegador)")
    ap.add_argument("--theme", choices=THEMES, default="jade", help="paleta de colores")
    ap.add_argument("--name", help="nombre para el saludo (opcional)")
    ap.add_argument("--chats", help="'auto' o ruta al zip de la exportación de claude.ai (opcional)")
    ap.add_argument("--no-cost", action="store_true", help="ocultar el costo equivalente a precio de API")
    ap.add_argument("--out", help="carpeta de salida (por defecto ~/anio-en-prompts/AÑO)")
    ap.add_argument("--video", action="store_true", help="exportar también video.mp4 y tarjeta.png")
    ap.add_argument("--no-open", action="store_true", help="no abrir el navegador")
    ap.add_argument("--check-deps", action="store_true", help="revisar dependencias del video y salir")
    ap.add_argument("--find-chats", action="store_true", help="buscar la exportación de claude.ai y salir")
    a = ap.parse_args()

    if a.check_deps:
        sys.exit(check_deps())
    if a.find_chats:
        f = find_chats()
        print(f"chats: {f}" if f else "chats: NO ENCONTRADO en ~/Downloads")
        sys.exit(0 if f else 1)

    chats = a.chats
    if chats == "auto":
        chats = find_chats()
        if not chats:
            print("Aviso: no encontré la exportación de claude.ai en ~/Downloads; sigo sin chats.")

    out = pathlib.Path(a.out).expanduser() if a.out else pathlib.Path.home() / "anio-en-prompts" / str(a.year)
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
        print("Chats de claude.ai: agregados." if r.returncode == 0
              else "Aviso: no pude leer la exportación de claude.ai; sigo sin chats.")

    s = data
    print(f"Año en Prompts {a.year}")
    print(f"  {s['prompts']:,} mensajes · {s['sessions']} sesiones · {s['projects']} proyectos")
    print(f"  {s['activeHours']} horas activas · racha de {s['longestStreak']} días · nivel {s['level']}")
    cost = "" if a.no_cost else f" (≈ US${s['costUSD']:,} a precio de API)"
    print(f"  {s['tokens']['total'] / 1e6:,.0f} millones de tokens{cost}")
    print(f"  desde el {s['since']} (Claude Code sólo guarda lo reciente)")
    print(f"Carpeta: {out}")

    if a.video:
        r = subprocess.run([sys.executable, str(HERE / "render.py"), str(out)])
        if r.returncode:
            print("No se pudo exportar el video; la historia en el navegador sí está lista.")
    if not a.no_open:
        ok = webbrowser.open((out / "index.html").as_uri())
        print("Abierto en tu navegador." if ok else f"Abre {out / 'index.html'} en tu navegador.")


if __name__ == "__main__":
    main()
