"""Privacy test: no user text may appear in the output.

Creates fake Claude Code sessions and a fake claude.ai export full of "canary"
strings (messages, paths, projects, commands, MCP tools, chat titles and
attachments). Runs the full build.py and checks that none reaches stats.json,
stats.js or index.html, and that the language and cost options are saved.
Usage: python3 -I tests/test_privacy.py
"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import zipfile

# Windows consoles default to a legacy code page; keep symbols like ≈ and · from crashing output.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

CANARIOS = ["CANARIO_MENSAJE_7731", "CANARIO_RUTA_4410", "CANARIO_PROYECTO_9902",
            "CANARIO_COMANDO_1187", "CANARIO_MCP_5523", "CANARIO_RESPUESTA_3306",
            "CANARIO_TITULO_CHAT_6610", "CANARIO_TEXTO_CHAT_2284", "CANARIO_ADJUNTO_8857",
            "CANARIO_NOMBRE_<script>"]
SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "scripts"


def linea(**d):
    return json.dumps(d) + "\n"


def sesiones(cfg):
    proj = cfg / "projects" / "-Users-ana-CANARIO_PROYECTO_9902"
    proj.mkdir(parents=True)
    ts = "2026-06-15T15:0{}:00Z"
    (proj / "s1.jsonl").write_text(
        linea(type="user", timestamp=ts.format(0), message={"content": "Arregla CANARIO_MENSAJE_7731 por favor"})
        + linea(type="assistant", timestamp=ts.format(1), message={
            "model": "claude-opus-5-5",
            "usage": {"input_tokens": 10, "output_tokens": 20},
            "content": [
                {"type": "text", "text": "Listo CANARIO_RESPUESTA_3306"},
                {"type": "tool_use", "name": "Edit", "input": {
                    "file_path": "/Users/ana/CANARIO_RUTA_4410/app.ts", "new_string": "x\ny"}},
                {"type": "tool_use", "name": "Bash", "input": {"command": "rm CANARIO_COMANDO_1187"}},
                {"type": "tool_use", "name": "mcp__CANARIO_MCP_5523__run", "input": {}},
            ]})
        + linea(type="user", timestamp=ts.format(2), message={"content": "otra vez"}), encoding="utf-8")


def exportacion(path):
    convs = [{
        "uuid": "1", "name": "CANARIO_TITULO_CHAT_6610", "summary": "CANARIO_TITULO_CHAT_6610",
        "chat_messages": [
            {"sender": "human", "created_at": "2026-03-02T10:00:00Z", "text": "hola CANARIO_TEXTO_CHAT_2284",
             "attachments": [{"file_name": "CANARIO_ADJUNTO_8857.pdf"}], "files": []},
            {"sender": "assistant", "created_at": "2026-03-02T10:00:05Z", "text": "CANARIO_RESPUESTA_3306"},
            {"sender": "human", "created_at": "2025-03-02T10:00:00Z", "text": "de otro año"},
        ]}]
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("export/conversations.json", json.dumps(convs))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        cfg = tmp / "claude"
        sesiones(cfg)
        exportacion(tmp / "conversations-000.zip")
        env = dict(os.environ, CLAUDE_CONFIG_DIR=str(cfg))
        for lang in ["es", "en", "pt", "fr"]:
            out = tmp / f"out-{lang}"
            subprocess.run([sys.executable, "-I", str(SCRIPTS / "build.py"), "--year", "2026", "--lang", lang,
                            "--name", "CANARIO_NOMBRE_<script>", "--no-cost", "--no-open",
                            "--chats", str(tmp / "conversations-000.zip"), "--out", str(out)],
                           env=env, check=True, stdout=subprocess.DEVNULL)
            texto = "".join((out / f).read_text(encoding="utf-8") for f in ["stats.json", "stats.js", "index.html"])
            datos = json.loads((out / "stats.json").read_text(encoding="utf-8"))
            fugas = [c for c in CANARIOS[:-1] if c in texto]
            if fugas:
                sys.exit(f"FAIL ({lang}): user text leaked: {fugas}")
            assert datos["prompts"] == 2, datos["prompts"]
            assert datos["topLanguages"][0][0] == "TypeScript"
            assert datos["lang"] == lang and datos["showCost"] is False
            ch = datos["chats"]
            assert (ch["conversations"], ch["messages"], ch["files"], ch["bestMonth"]) == (1, 1, 1, 3), ch
    print("OK: no canary appears in the output (4 languages, with chats); counts and options are correct.")


if __name__ == "__main__":
    main()
