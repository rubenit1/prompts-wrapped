# Año en Prompts

Tu año con Claude Code en una historia animada, una tarjeta para compartir y un video con música. Escribes `/wrapped` y listo.

> **Proyecto libre y no oficial.** No está hecho, patrocinado ni avalado por Anthropic. "Claude" y "Claude Code" son marcas de Anthropic y aquí se mencionan sólo para describir con qué funciona.

## Instalar

Dentro de Claude Code:

```
/plugin marketplace add rubenit1/anio-en-prompts
/plugin install anio-en-prompts@anio-en-prompts
```

## Usar

```
/wrapped
```

Sin argumentos, te muestra un menú para elegir qué incluir:

- **Video y tarjeta PNG**: revisa si tienes ffmpeg y Playwright y, con tu permiso, los instala.
- **Chats de claude.ai**: busca tu exportación en Descargas y, si no está, te explica cómo pedirla.
- **Ocultar el costo**: no muestra el valor equivalente a precio de API.
- **Paleta de colores**: jade, atardecer, océano, uva o grafito.

También puedes pasar todo de una vez:

```
/wrapped 2026 video chats sin-costo océano Ana
```

Si otro plugin ya usa `/wrapped`, escribe `/anio-en-prompts:wrapped`.

- Un año de 4 cifras elige el año (por defecto, el actual).
- `es`, `en`, `pt` o `fr` elige el idioma; si no, se usa el tuyo.
- `jade`, `atardecer`, `océano`, `uva` o `grafito` elige la paleta.
- Cualquier otra palabra es el nombre del saludo.

La historia se abre en tu navegador. Avanza con clic o con la flecha derecha. Todo queda en `~/anio-en-prompts/AÑO/`.

**Idiomas:** español, inglés, portugués y francés.

### Requisitos

| Para | Necesitas |
|---|---|
| Historia en el navegador | Python 3.9 o superior |
| Video y tarjeta PNG (opcional) | `ffmpeg` y `pip install playwright && playwright install chromium` |

## Qué datos usa

Sólo tus sesiones locales de Claude Code (`~/.claude/projects`). El script cuenta y guarda **números agregados**:

- mensajes, sesiones, proyectos (sólo cuántos), horas activas, rachas, hora y día pico;
- tokens y su valor equivalente a precio de API (no es lo que pagaste si tienes suscripción);
- lenguajes por extensión de archivo, herramientas agrupadas por tipo, modelos usados.

Nunca guarda texto de tus mensajes, rutas, nombres de proyectos, de archivos ni de conectores. Nada sale de tu computadora: no hay servidor, cuenta ni telemetría. La prueba `tests/test_privacidad.py` siembra textos "canario" en sesiones falsas y falla si alguno aparece en la salida.

### ¿Y mis chats de claude.ai?

Para eso existe el resumen oficial: **Configuración → Bienestar → Reflexión** en claude.ai. Si además quieres sumar tus totales al wrapped, exporta tus datos (Configuración → Privacidad → Exportar datos), guarda `conversations-000.zip` en Descargas y escribe:

```
/wrapped chats
```

### ¿Por qué sólo aparecen los últimos meses?

Claude Code borra por defecto las sesiones de más de 30 días. Para tener tu año completo la próxima vez, sube `cleanupPeriodDays` en `~/.claude/settings.json`, por ejemplo a `400`.

## Música

La música del video se genera con código en `scripts/music.py`, sin muestras ni pistas de terceros, así que puedes publicar tu video sin problemas de derechos.

## Licencia

Código bajo licencia MIT. Ver [LICENSE](LICENSE).
