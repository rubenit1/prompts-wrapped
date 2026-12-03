# Prompts Wrapped

**English** · [Español](README.es.md)

Your year with Claude Code as an animated story, a shareable card and a video with music. Type `/wrapped` and you're done.

> **Free, unofficial project.** It is not made, sponsored or endorsed by Anthropic. "Claude" and "Claude Code" are Anthropic trademarks, mentioned here only to describe what this works with.

<p align="center"><img src="docs/card.png" width="320" alt="Shareable Prompts Wrapped card"></p>

![The story: greeting, messages, peak hour, favorite tools and the final card](docs/story.png)

<sub>Screenshots use made-up demo data.</sub>

## How to use

### 1. Install the plugin

Inside Claude Code, run these two commands:

```
/plugin marketplace add rubenit1/prompts-wrapped
/plugin install prompts-wrapped@prompts-wrapped
```

### 2. Type `/wrapped`

```
/wrapped
```

If another plugin already uses `/wrapped`, type `/prompts-wrapped:wrapped`.

### 3. Pick your options

Claude shows a menu with two questions. Your Claude Code stats are always included.

**What to include** (pick any):

- **Video and PNG card**: Claude checks whether you have ffmpeg and Playwright and, with your permission, installs them.
- **claude.ai chats**: Claude looks for your data export in Downloads; if it is not there, it explains how to request it (see [below](#add-your-claudeai-chats)).
- **Hide the cost**: does not show what your usage would cost at API prices.

**Color palette** (pick one): orange (default), jade, sunset, ocean, grape or graphite.

### 4. Watch your story

It opens in your browser. Click or press the right arrow key to advance, and the left arrow key to go back. Everything is saved in `~/prompts-wrapped/YEAR/` (on Windows, `%USERPROFILE%\prompts-wrapped\YEAR\`):

| File | What it is |
|---|---|
| `index.html` | The animated story. Open it again any time. |
| `card.png` | The summary card, ready to post (if you chose video). |
| `video.mp4` | A vertical video with original music (if you chose video). |

### Skip the menu

Pass everything at once, in any of the four languages:

```
/wrapped 2026 video chats no-cost ocean Ana
```

- A 4-digit number picks the year (default: the current one).
- `en`, `es`, `pt` or `fr` picks the language; otherwise yours is used.
- `orange`, `jade`, `sunset`, `ocean`, `grape` or `graphite` picks the palette.
- Any other word is the name for the greeting.

### Add your claude.ai chats

1. On claude.ai, open **Settings → Privacy → Export data**.
2. Wait for the email, usually a few minutes. The link **works only once**.
3. Download `conversations-000.zip` to your **Downloads** folder. If the link gives you a small list of files, download the zip from that list.
4. Run `/wrapped chats`.

If you just want a summary of your chats without exporting anything, claude.ai has an official one: **Settings → Wellbeing → Reflect**.

## Languages and palettes

English, Spanish, Portuguese and French. Six palettes: orange (default), jade, sunset, ocean, grape and graphite.

![The card in the six palettes](docs/palettes.png)

![The same story in Spanish, Portuguese and French](docs/languages.png)

## Requirements

Works on **Windows, macOS and Linux**.

| For | You need |
|---|---|
| Browser story | Python 3.9 or later |
| Video and PNG card (optional) | ffmpeg and Playwright with Chromium |

You don't need to install anything by hand: when you pick the video, Claude checks what is missing and installs it with your permission. If you prefer to do it yourself:

| System | Python | ffmpeg | Playwright |
|---|---|---|---|
| Windows | [python.org](https://www.python.org/downloads/), ticking "Add python.exe to PATH" | `winget install Gyan.FFmpeg` | `py -3 -m pip install playwright` then `py -3 -m playwright install chromium` |
| macOS | Comes with the Xcode tools, or [python.org](https://www.python.org/downloads/) | `brew install ffmpeg` | `python3 -m pip install playwright` then `python3 -m playwright install chromium` |
| Linux | Your package manager | `sudo apt install ffmpeg` | `python3 -m pip install playwright` then `python3 -m playwright install chromium` |

On Windows, reopen the terminal after installing ffmpeg so it is found.

## What data it uses

Only your local Claude Code sessions (`~/.claude/projects`). The script counts and saves **aggregate numbers**:

- messages, sessions, projects (only how many), active hours, streaks, peak hour and day;
- tokens and their API-price equivalent (not what you paid if you have a subscription);
- languages by file extension, tools grouped by type, models used.

It never saves the text of your messages, paths, or project, file or connector names. Nothing leaves your machine: no server, no account, no telemetry. The `tests/test_privacy.py` test plants "canary" strings in fake sessions and a fake claude.ai export, and fails if any of them shows up in the output.

### Why do only the last few months show up?

By default Claude Code deletes sessions older than 30 days. To get your full year next time, raise `cleanupPeriodDays` in `~/.claude/settings.json` (on Windows, `%USERPROFILE%\.claude\settings.json`), for example to `400`.

## Music

The video's music is generated in code in `scripts/music.py`, with no third-party samples or tracks, so you can post your video without copyright issues.

## License

Code under the MIT license. See [LICENSE](LICENSE).
