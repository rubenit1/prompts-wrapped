"""Año en Prompts: lee tus sesiones locales de Claude Code y saca SOLO números agregados.

No guarda texto de mensajes, nombres de proyectos, rutas, nombres de skills
ni nada que identifique un proyecto. Nada sale de tu computadora.

Uso: python3 -I stats.py [--year 2026] [--name Ana] [--out carpeta]
"""
import collections
import datetime as dt
import json
import pathlib
import argparse
import os
import sys

ROOT = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR", pathlib.Path.home() / ".claude")) / "projects"
IDLE = dt.timedelta(minutes=30)  # una pausa más larga no cuenta como tiempo activo

# Extensión -> lenguaje (sólo se cuenta la extensión, nunca la ruta)
LANG = {
    ".cs": "C#", ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript",
    ".mjs": "JavaScript", ".py": "Python", ".sql": "SQL", ".html": "HTML", ".css": "CSS", ".scss": "CSS",
    ".java": "Java", ".swift": "Swift", ".kt": "Kotlin", ".go": "Go", ".rs": "Rust", ".ps1": "PowerShell",
    ".psm1": "PowerShell", ".sh": "Shell", ".zsh": "Shell", ".md": "Markdown", ".json": "JSON",
    ".yml": "YAML", ".yaml": "YAML", ".xml": "XML", ".csproj": "XML", ".razor": "C#", ".cshtml": "C#",
    ".php": "PHP", ".rb": "Ruby", ".dart": "Dart", ".vue": "Vue", ".svelte": "Svelte", ".cbl": "COBOL",
    ".cob": "COBOL", ".cpy": "COBOL", ".ipynb": "Python",
}
# Herramientas agrupadas en claves neutras (la página las traduce); los conectores se agrupan para no revelar nada
FRIENDLY = {
    "Bash": "terminal", "Read": "read", "Edit": "edit", "Write": "write",
    "Grep": "search", "Glob": "search", "Agent": "agents", "Task": "agents",
    "WebSearch": "web", "WebFetch": "web", "Skill": "skills", "TodoWrite": "plan",
    "mcp__ccd_turn__update_plan": "plan", "NotebookEdit": "edit",
}
# Precio API por millón de tokens (USD): entrada, salida, lectura de caché.
# Escritura de caché: 1.25x la entrada (5 min) o 2x (1 h). Fuente: tabla de precios de la API, nov 2026.
PRICES = {
    "claude-fable-5-2": (8, 40, .20), "claude-fable-5-1": (10, 50, .25), "claude-fable-5": (10, 50, 1),
    "claude-opus-5-5": (4, 20, .20), "claude-opus-5": (5, 25, .50), "claude-opus-4-8": (5, 25, .50),
    "claude-opus-4-7": (5, 25, .50), "claude-opus-4-6": (5, 25, .50),
    "claude-sonnet-5-5": (2, 10, .10), "claude-sonnet-5": (2, 10, .20), "claude-sonnet-4-6": (3, 15, .30),
    "claude-haiku-5-5": (.10, .50, .01), "claude-haiku-4-5": (1, 5, .10),
}


def price_of(model):
    """Busca el precio por prefijo más largo (ignora sufijos como [1m] o fechas)."""
    m = (model or "").lower()
    best = max((k for k in PRICES if m.startswith(k)), key=len, default=None)
    return PRICES.get(best)


def cost_of(model, u):
    p = price_of(model)
    if not p:
        return 0.0
    inp, out, read = p
    cc = u.get("cache_creation") or {}
    w1h = cc.get("ephemeral_1h_input_tokens") or 0
    w5m = (u.get("cache_creation_input_tokens") or 0) - w1h
    return ((u.get("input_tokens") or 0) * inp + (u.get("output_tokens") or 0) * out
            + (u.get("cache_read_input_tokens") or 0) * read + w5m * inp * 1.25 + w1h * inp * 2) / 1e6


def tool_group(name):
    if name in FRIENDLY:
        return FRIENDLY[name]
    if name.startswith("mcp__claude-in-chrome") or name.startswith("mcp__Claude_Browser"):
        return "browser"
    if name.startswith("mcp__computer-use"):
        return "computer"
    if name.startswith("mcp__ccd") or name.startswith("mcp__terminal"):
        return "app"
    if name.startswith("mcp__"):
        return "connectors"
    return "other"


def model_name(m):
    m = (m or "").lower()
    for fam in ("opus", "sonnet", "haiku", "fable"):
        if fam in m:
            return fam.capitalize()
    return None


def is_prompt(d):
    """Mensaje que escribió la persona (no resultados de herramientas ni mensajes internos)."""
    if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
        return False
    c = (d.get("message") or {}).get("content")
    if isinstance(c, str):
        return not c.startswith("<")
    if isinstance(c, list):
        return any(p.get("type") == "text" and not p.get("text", "").startswith("<") for p in c)
    return False


def words(d):
    c = d["message"]["content"]
    text = c if isinstance(c, str) else " ".join(p.get("text", "") for p in c if p.get("type") == "text")
    return len(text.split())


def collect(YEAR, greet=None):
    sessions = []
    projects = set()
    prompts = words_typed = replies = 0
    tokens = collections.Counter()
    cost = 0.0
    models = collections.Counter()
    tools = collections.Counter()
    langs = collections.Counter()
    hours = collections.Counter()
    weekdays = collections.Counter()
    months = collections.Counter()
    days = collections.Counter()
    lines_written = 0
    files_touched = set()

    for f in ROOT.glob("*/*.jsonl"):
        stamps = []
        s_prompts = 0
        for line in f.open(encoding="utf-8", errors="ignore"):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ts = d.get("timestamp")
            if not ts:
                continue
            t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()
            if t.year != YEAR:
                continue
            stamps.append(t)
            if is_prompt(d):
                prompts += 1
                s_prompts += 1
                words_typed += words(d)
                hours[t.hour] += 1
                weekdays[t.weekday()] += 1
                months[t.month] += 1
                days[t.date()] += 1
            elif d.get("type") == "assistant" and not d.get("isSidechain"):
                msg = d.get("message") or {}
                u = msg.get("usage") or {}
                for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
                    tokens[k] += u.get(k) or 0
                cost += cost_of(msg.get("model"), u)
                mn = model_name(msg.get("model"))
                if mn:
                    models[mn] += 1
                for p in msg.get("content") or []:
                    if p.get("type") == "text":
                        replies += 1
                    if p.get("type") != "tool_use":
                        continue
                    name = p.get("name", "")
                    tools[tool_group(name)] += 1
                    inp = p.get("input") or {}
                    if name in ("Edit", "Write", "NotebookEdit") and inp.get("file_path"):
                        path = pathlib.PurePath(inp["file_path"])
                        lang = LANG.get(path.suffix.lower())
                        if lang:
                            langs[lang] += 1
                        files_touched.add(hash(inp["file_path"]))  # sólo para contar distintos
                        body = inp.get("content") or inp.get("new_string") or ""
                        lines_written += body.count("\n") + (1 if body else 0)
        if not stamps or s_prompts == 0:
            continue
        projects.add(hash(f.parent.name))  # sólo para contar distintos
        stamps.sort()
        active = sum(((b - a) for a, b in zip(stamps, stamps[1:]) if b - a < IDLE), dt.timedelta())
        sessions.append({"start": stamps[0], "active": active, "prompts": s_prompts})

    if not sessions:
        sys.exit(f"No encontré sesiones de Claude Code de {YEAR} en {ROOT}.\n"
                 "Claude Code borra por defecto las sesiones de más de 30 días "
                 "(ajuste cleanupPeriodDays en settings.json).")

    # racha más larga de días seguidos
    ds = sorted(days)
    best = cur = 1
    for a, b in zip(ds, ds[1:]):
        cur = cur + 1 if (b - a).days == 1 else 1
        best = max(best, cur)

    total_active = sum((s["active"] for s in sessions), dt.timedelta())
    longest = max(sessions, key=lambda s: s["active"])
    night = sum(v for h, v in hours.items() if h >= 22 or h < 5)
    peak_hour = max(hours, key=hours.get)
    total_tokens = sum(tokens.values())
    lang_total = sum(langs.values()) or 1
    tool_total = sum(tools.values()) or 1

    hours_active = total_active.total_seconds() / 3600
    level = ("legend" if hours_active >= 300 else "architect" if hours_active >= 150 else
             "ninja" if hours_active >= 60 else "apprentice" if hours_active >= 15 else "curious")

    stats = {
        "year": YEAR,
        "name": (greet or "").strip()[:30] or None,
        "sessions": len(sessions),
        "projects": len(projects),
        "prompts": prompts,
        "replies": replies,
        "wordsTyped": words_typed,
        "activeHours": round(hours_active, 1),
        "activeDays": len(days),
        "longestStreak": best,
        "longestSessionHours": round(longest["active"].total_seconds() / 3600, 1),
        "busiestDay": {"date": max(days, key=days.get).isoformat(), "prompts": max(days.values())},
        "bestMonth": max(months, key=months.get),  # 1-12
        "bestWeekday": max(weekdays, key=weekdays.get),  # 0 = lunes
        "peakHour": peak_hour,
        "nightOwlPct": round(100 * night / prompts),
        "hoursHistogram": [hours.get(h, 0) for h in range(24)],
        "monthsHistogram": [months.get(m, 0) for m in range(1, 13)],
        "tokens": {"total": total_tokens, "output": tokens["output_tokens"],
                   "cacheRead": tokens["cache_read_input_tokens"]},
        "costUSD": round(cost),
        "models": dict(models.most_common()),
        "topTools": [[k, round(100 * v / tool_total)] for k, v in tools.most_common(6)],
        "toolCalls": sum(tools.values()),
        "topLanguages": [[k, round(100 * v / lang_total)] for k, v in langs.most_common(5)],
        "filesTouched": len(files_touched),
        "linesWritten": lines_written,
        "level": level,
        "since": min(s["start"] for s in sessions).date().isoformat(),
    }
    return stats


def write(stats, out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False))
    (out / "stats.js").write_text("window.STATS = " + json.dumps(stats, ensure_ascii=False) + ";\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--year", type=int, default=dt.date.today().year)
    ap.add_argument("--name", help="nombre para el saludo (opcional)")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    stats = collect(a.year, a.name)
    write(stats, a.out)
    print(json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
