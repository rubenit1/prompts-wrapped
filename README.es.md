# Prompts Wrapped

[English](README.md) · **Español**

Tu año con Claude Code en una historia animada, una tarjeta para compartir y un video con música. Escribes `/wrapped` y listo.

> **Proyecto libre y no oficial.** No está hecho, patrocinado ni avalado por Anthropic. "Claude" y "Claude Code" son marcas de Anthropic y aquí se mencionan sólo para describir con qué funciona.

<p align="center"><img src="docs/card.png" width="320" alt="Tarjeta para compartir de Prompts Wrapped"></p>

![La historia: saludo, mensajes, hora pico, herramientas favoritas y la tarjeta final](docs/story.png)

<sub>Las capturas usan datos de demostración inventados.</sub>

## Cómo usarlo

### 1. Instala el plugin

Dentro de Claude Code, ejecuta estos dos comandos:

```
/plugin marketplace add rubenit1/prompts-wrapped
/plugin install prompts-wrapped@prompts-wrapped
```

### 2. Escribe `/wrapped`

```
/wrapped
```

Si otro plugin ya usa `/wrapped`, escribe `/prompts-wrapped:wrapped`.

### 3. Elige tus opciones

Claude muestra un menú con dos preguntas. Tus estadísticas de Claude Code se incluyen siempre.

**Qué incluir** (elige las que quieras):

- **Video y tarjeta PNG**: Claude revisa si tienes ffmpeg y Playwright y, con tu permiso, los instala.
- **Chats de claude.ai**: Claude busca tu exportación en Descargas; si no está, te explica cómo pedirla (ver [abajo](#suma-tus-chats-de-claudeai)).
- **Ocultar el costo**: no muestra cuánto costaría tu uso a precio de API.

**Paleta de colores** (elige una): naranja (por defecto), jade, atardecer, océano, uva o grafito.

### 4. Mira tu historia

Se abre en tu navegador. Avanza con clic o con la flecha derecha; retrocede con la flecha izquierda. Todo queda en `~/prompts-wrapped/AÑO/` (en Windows, `%USERPROFILE%\prompts-wrapped\AÑO\`):

| Archivo | Qué es |
|---|---|
| `index.html` | La historia animada. Ábrela cuando quieras. |
| `card.png` | La tarjeta resumen, lista para publicar (si elegiste video). |
| `video.mp4` | Un video vertical con música original (si elegiste video). |

### Sin menú

Pasa todo de una vez, en cualquiera de los cuatro idiomas:

```
/wrapped 2026 video chats sin-costo océano Ana
```

- Un año de 4 cifras elige el año (por defecto, el actual).
- `es`, `en`, `pt` o `fr` elige el idioma; si no, se usa el tuyo.
- `naranja`, `jade`, `atardecer`, `océano`, `uva` o `grafito` elige la paleta.
- Cualquier otra palabra es el nombre del saludo.

### Suma tus chats de claude.ai

1. En claude.ai, abre **Configuración → Privacidad → Exportar datos**.
2. Espera el correo, normalmente unos minutos. El enlace **sirve una sola vez**.
3. Descarga `conversations-000.zip` en tu carpeta **Descargas**. Si el enlace te da una lista pequeña de archivos, descarga el zip desde esa lista.
4. Ejecuta `/wrapped chats`.

Si sólo quieres un resumen de tus chats sin exportar nada, claude.ai tiene uno oficial: **Configuración → Bienestar → Reflexión**.

## Idiomas y paletas

Inglés, español, portugués y francés. Seis paletas: naranja (por defecto), jade, atardecer, océano, uva y grafito.

![La tarjeta en las seis paletas](docs/palettes.png)

![La misma historia en español, portugués y francés](docs/languages.png)

## Requisitos

Funciona en **Windows, macOS y Linux**.

| Para | Necesitas |
|---|---|
| Historia en el navegador | Python 3.9 o superior |
| Video y tarjeta PNG (opcional) | ffmpeg y Playwright con Chromium |

No necesitas instalar nada a mano: si eliges el video, Claude revisa qué falta y lo instala con tu permiso. Si prefieres hacerlo tú:

| Sistema | Python | ffmpeg | Playwright |
|---|---|---|---|
| Windows | [python.org](https://www.python.org/downloads/), marcando "Add python.exe to PATH" | `winget install Gyan.FFmpeg` | `py -3 -m pip install playwright` y luego `py -3 -m playwright install chromium` |
| macOS | Viene con las herramientas de Xcode, o [python.org](https://www.python.org/downloads/) | `brew install ffmpeg` | `python3 -m pip install playwright` y luego `python3 -m playwright install chromium` |
| Linux | Tu gestor de paquetes | `sudo apt install ffmpeg` | `python3 -m pip install playwright` y luego `python3 -m playwright install chromium` |

En Windows, cierra y vuelve a abrir la terminal después de instalar ffmpeg para que se encuentre.

## Qué datos usa

Sólo tus sesiones locales de Claude Code (`~/.claude/projects`). El script cuenta y guarda **números agregados**:

- mensajes, sesiones, proyectos (sólo cuántos), horas activas, rachas, hora y día pico;
- tokens y su valor equivalente a precio de API (no es lo que pagaste si tienes suscripción);
- lenguajes por extensión de archivo, herramientas agrupadas por tipo, modelos usados.

Nunca guarda texto de tus mensajes, rutas, ni nombres de proyectos, archivos o conectores. Nada sale de tu computadora: no hay servidor, cuenta ni telemetría. La prueba `tests/test_privacy.py` siembra textos "canario" en sesiones falsas y en una exportación falsa de claude.ai, y falla si alguno aparece en la salida.

### ¿Por qué sólo aparecen los últimos meses?

Claude Code borra por defecto las sesiones de más de 30 días. Para tener tu año completo la próxima vez, sube `cleanupPeriodDays` en `~/.claude/settings.json` (en Windows, `%USERPROFILE%\.claude\settings.json`), por ejemplo a `400`.

## Música

La música del video se genera con código en `scripts/music.py`, sin muestras ni pistas de terceros, así que puedes publicar tu video sin problemas de derechos.

## Licencia

Código bajo licencia MIT. Ver [LICENSE](LICENSE).
