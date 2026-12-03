"""Prueba de privacidad: ningún texto del usuario puede aparecer en la salida.

Crea sesiones falsas de Claude Code y una exportación falsa de claude.ai llenas de
textos "canario" (mensajes, rutas, proyectos, comandos, herramientas MCP, títulos
y adjuntos de chats). Corre build.py completo y revisa que ninguno llegue a
stats.json, stats.js ni index.html, y que las opciones de idioma y costo se guarden.
Uso: python3 -I tests/test_privacidad.py
"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import zipfile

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
        + linea(type="user", timestamp=ts.format(2), message={"content": "otra vez"}))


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
            out = tmp / f"salida-{lang}"
            subprocess.run([sys.executable, "-I", str(SCRIPTS / "build.py"), "--year", "2026", "--lang", lang,
                            "--name", "CANARIO_NOMBRE_<script>", "--no-cost", "--no-open",
                            "--chats", str(tmp / "conversations-000.zip"), "--out", str(out)],
                           env=env, check=True, stdout=subprocess.DEVNULL)
            texto = "".join((out / f).read_text() for f in ["stats.json", "stats.js", "index.html"])
            datos = json.loads((out / "stats.json").read_text())
            fugas = [c for c in CANARIOS[:-1] if c in texto]
            if fugas:
                sys.exit(f"FALLA ({lang}): se filtró texto del usuario: {fugas}")
            assert datos["prompts"] == 2, datos["prompts"]
            assert datos["topLanguages"][0][0] == "TypeScript"
            assert datos["lang"] == lang and datos["showCost"] is False
            ch = datos["chats"]
            assert (ch["conversations"], ch["messages"], ch["files"], ch["bestMonth"]) == (1, 1, 1, 3), ch
    print("OK: ningún canario aparece en la salida (4 idiomas, con chats); conteos y opciones correctos.")


if __name__ == "__main__":
    main()
