---
name: wrapped
description: Arma el resumen anual de Claude Code del usuario ("Año en Prompts" / "Year in Prompts") como historia animada en el navegador, con tarjeta PNG, video y chats de claude.ai opcionales. En español, inglés, portugués o francés. Úsalo cuando pida su wrapped, su resumen del año o sus estadísticas de Claude Code.
argument-hint: "[año] [video] [chats] [sin-costo] [es|en|pt|fr] [paleta] [nombre]"
disable-model-invocation: true
allowed-tools: Bash(python3 -I *) Bash(python -I *) Read AskUserQuestion
---

# Año en Prompts

Genera el resumen anual de Claude Code de la persona. Todo corre en su computadora y sólo produce números agregados.

## Reglas de privacidad (obligatorias)

- No leas ni abras los archivos de `~/.claude/projects` ni el zip de claude.ai tú mismo. Sólo los scripts los procesan.
- No muestres, cites ni resumas texto de conversaciones, títulos, rutas, nombres de proyectos o de archivos.
- No subas ni envíes la salida a ningún servicio. La carpeta queda en la computadora de la persona.

## Idioma

Habla con la persona en su idioma durante todo el flujo: el de sus mensajes, o el que indique `$ARGUMENTS` (`es`, `en`, `pt`, `fr`). Pasa ese idioma con `--lang`. Si no es ninguno de los cuatro, usa `--lang en` y sigue hablando en su idioma.

## Pasos

### 1. Leer `$ARGUMENTS`

- Un número de 4 cifras es el año (`--year`); si no hay, el año actual.
- `video` (o `vídeo`) pide video y tarjeta PNG.
- `chats` pide sumar los chats de claude.ai.
- `sin-costo`, `no-cost`, `sem-custo` o `sans-cout` oculta el costo (`--no-cost`).
- `es`, `en`, `pt` o `fr` fija el idioma.
- Un nombre de paleta la elige (`--theme`), en cualquier idioma: `jade`; `atardecer`/`sunset`/`pôr-do-sol`/`coucher`; `oceano`/`océano`/`ocean`/`océan`; `uva`/`grape`/`raisin`; `grafito`/`graphite`. Si no hay, usa `jade`.
- Una ruta a un `.zip` es la exportación de claude.ai (`--chats RUTA`).
- Cualquier otra palabra es el nombre para el saludo (`--name`).

### 2. Menú

Si `$ARGUMENTS` viene vacío, haz **una sola** llamada a AskUserQuestion con dos preguntas, con las etiquetas en el idioma de la persona.

**Pregunta 1 — qué incluir** (`multiSelect: true`). Las estadísticas de Claude Code se incluyen siempre; las opciones son:

| Opción | Descripción para mostrar |
|---|---|
| Video y tarjeta PNG | Exporta `video.mp4` con música y `tarjeta.png` para compartir. Necesita ffmpeg y Playwright; reviso si los tienes. |
| Chats de claude.ai | Suma tus conversaciones de claude.ai. Necesita la exportación de tus datos; te guío. |
| Ocultar el costo | No muestra cuánto costaría tu uso a precio de API. |

**Pregunta 2 — paleta de colores** (`multiSelect: false`). Pon `jade` primero como recomendada:

| Opción | Valor | Descripción para mostrar |
|---|---|---|
| Jade | `jade` | Verde jade con acentos dorados. |
| Atardecer | `sunset` | Coral y terracota con acentos ámbar. |
| Océano | `ocean` | Azul profundo con acentos turquesa. |
| Uva | `grape` | Violeta con acentos rosa. |

Si escribe otra cosa en "Otro", usa `graphite` si menciona gris, negro o minimalista; si no, la más parecida de las cinco.

Si la persona no elige nada en la pregunta 1, sigue sólo con Claude Code. Si `$ARGUMENTS` ya trae opciones, no muestres el menú.

### 3. Si eligió chats de claude.ai

1. Busca la exportación: `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/build.py" --find-chats`.
2. Si aparece `chats: RUTA`, úsala con `--chats RUTA`.
3. Si dice `NO ENCONTRADO`, explica en pocas líneas:
   - En claude.ai: **Configuración → Privacidad → Exportar datos**. Llega un correo en unos minutos.
   - El enlace del correo **sirve una sola vez**. Si al abrirlo baja un archivo pequeño (una lista de archivos), lo que sirve es el zip `conversations-000.zip`.
   - Guárdalo en **Descargas** y vuelve a escribir `/wrapped chats`.
   - Si tiene la extensión Claude en Chrome, puede pedirte que abras el correo y descargues el zip por él; el clic en "Exportar" lo hace la persona.
   - Para un resumen de sus chats sin exportar nada existe el oficial de Anthropic: **Configuración → Bienestar → Reflexión** en claude.ai.

   Pregunta si sigue ahora sin chats o espera a tener el zip. No bloquees el resto.

### 4. Si eligió video y PNG

1. Revisa: `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/build.py" --check-deps`.
2. Si todo dice `OK`, sigue.
3. Si algo dice `FALTA`, muestra qué falta y los comandos que imprimió el script. Pide permiso antes de instalar nada; con su sí, corre cada comando y vuelve a revisar.
   - En macOS sin Homebrew, no lo instales tú: indícale https://brew.sh y sigue sin video.
   - Si la instalación falla, sigue sin video. La historia en el navegador funciona igual.

### 5. Generar

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/build.py" --year AÑO --lang IDIOMA --theme PALETA [--name NOMBRE] [--chats RUTA] [--no-cost] [--video]
```

En Windows, si `python3` no existe, usa `python`.

Si el script dice que no encontró sesiones, explica que Claude Code borra por defecto las sesiones de más de 30 días y que puede subir `cleanupPeriodDays` en `~/.claude/settings.json` (por ejemplo a `400`) para tener el año completo la próxima vez.

### 6. Responder

Corto y en el idioma de la persona:

- 3 o 4 cifras destacadas de lo que imprimió el script (sin el costo si lo ocultó);
- la carpeta de salida, y que se abrió en su navegador (clic o flecha derecha para avanzar);
- si hay video, dónde quedaron `video.mp4` y `tarjeta.png`, listos para compartir;
- una línea: proyecto libre y no oficial, sin afiliación con Anthropic.
