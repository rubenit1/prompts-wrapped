---
name: wrapped
description: Builds the user's Claude Code year in review ("Prompts Wrapped") as an animated story in the browser, with an optional PNG card, video and claude.ai chat totals. In English, Spanish, Portuguese or French. Use it when the user asks for their wrapped, their year in review or their Claude Code stats.
argument-hint: "[year] [video] [chats] [no-cost] [en|es|pt|fr] [palette] [name]"
disable-model-invocation: true
allowed-tools: Bash(python3 -I *) Bash(python -I *) Bash(py -3 -I *) Read AskUserQuestion
---

# Prompts Wrapped

Build the person's Claude Code year in review. Everything runs on their machine and produces aggregate numbers only.

## Privacy rules (mandatory)

- Do not read or open the files in `~/.claude/projects` or the claude.ai zip yourself. Only the scripts process them.
- Do not show, quote or summarize conversation text, titles, paths, project names or file names.
- Do not upload or send the output to any service. The folder stays on the person's machine.

## Language

Talk to the person in their language throughout: the language of their messages, or the one given in `$ARGUMENTS` (`en`, `es`, `pt`, `fr`). Pass it with `--lang`. If it is none of the four, use `--lang en` and keep talking in their language.

## Python command

All commands below are written with `PY`. Replace it with the command that works on this machine:

- macOS and Linux: `python3`.
- Windows: `python`. If that fails or opens the Microsoft Store, use `py -3`. Do not use `python3` on Windows: it is often a Store shortcut that does nothing.

If none works, tell the person to install Python 3.9 or later from https://www.python.org/downloads/ (on Windows, ticking "Add python.exe to PATH") and stop.

## Steps

### 1. Read `$ARGUMENTS`

Words may come in any of the four languages.

- A 4-digit number is the year (`--year`); default is the current year.
- `video` (or `vídeo`) asks for the video and PNG card (`--video`).
- `chats` asks to add the claude.ai chats.
- `no-cost`, `sin-costo`, `sem-custo` or `sans-cout` hides the cost (`--no-cost`).
- `en`, `es`, `pt` or `fr` sets the language.
- A palette name picks it (`--theme`): `orange`/`naranja`/`laranja`; `jade`; `sunset`/`atardecer`/`pôr-do-sol`/`coucher`; `ocean`/`océano`/`oceano`/`océan`; `grape`/`uva`/`raisin`; `graphite`/`grafito`. Default `orange`.
- A path to a `.zip` is the claude.ai export (`--chats PATH`).
- Any other word is the name for the greeting (`--name`).

### 2. Menu

If `$ARGUMENTS` is empty, make **one** AskUserQuestion call with two questions, labels in the person's language.

**Question 1: what to include** (`multiSelect: true`). Claude Code stats are always included; the options are:

| Option | Description to show |
|---|---|
| Video and PNG card | Exports `video.mp4` with music and `card.png` to share. Needs ffmpeg and Playwright; I check whether you have them. |
| claude.ai chats | Adds your claude.ai conversations. Needs your data export; I guide you. |
| Hide the cost | Does not show what your usage would cost at API prices. |

**Question 2: color palette** (`multiSelect: false`). Put `orange` first as recommended:

| Option | Value | Description to show |
|---|---|---|
| Orange | `orange` | Bright orange and white. |
| Jade | `jade` | Jade green with gold accents. |
| Ocean | `ocean` | Deep blue with turquoise accents. |
| Grape | `grape` | Violet with pink accents. |

If they type something else under "Other", use `sunset` when they mention coral, red or sunset, and `graphite` when they mention gray, black or minimal; otherwise the closest of the six.

If they pick nothing in question 1, continue with Claude Code only. If `$ARGUMENTS` already has options, skip the menu.

### 3. If they chose claude.ai chats

1. Look for the export: `PY -I "${CLAUDE_PLUGIN_ROOT}/scripts/build.py" --find-chats`.
2. If it prints `chats: PATH`, use it with `--chats PATH`.
3. If it prints `NOT FOUND`, explain briefly:
   - On claude.ai: **Settings → Privacy → Export data**. An email arrives within minutes.
   - The email link **works only once**. If it downloads a small file (a list of files), the one that matters is the `conversations-000.zip` zip.
   - Save it to **Downloads** and run `/wrapped chats` again.
   - With the Claude in Chrome extension, they can ask Claude to open the email and download the zip; the person clicks "Export" themselves.
   - For a summary of their chats without exporting anything, there is Anthropic's official one: **Settings → Wellbeing → Reflect** on claude.ai.

   Ask whether to continue now without chats or wait for the zip. Do not block the rest.

### 4. If they chose video and PNG

1. Check: `PY -I "${CLAUDE_PLUGIN_ROOT}/scripts/build.py" --check-deps`.
2. If everything says `OK`, continue.
3. If something says `MISSING`, show what is missing and the commands the script printed. Ask permission before installing anything; on a yes, run each command and check again.
   - On Windows, ffmpeg installs with `winget install Gyan.FFmpeg`; after that, the terminal may need to be reopened for `ffmpeg` to be found. If `winget` is missing, point them to https://www.gyan.dev/ffmpeg/builds/ and continue without video.
   - On macOS without Homebrew, do not install it yourself: point them to https://brew.sh and continue without video.
   - If an install fails, continue without video. The browser story works anyway.

### 5. Build

```bash
PY -I "${CLAUDE_PLUGIN_ROOT}/scripts/build.py" --year YEAR --lang LANG --theme PALETTE [--name NAME] [--chats PATH] [--no-cost] [--video]
```

If the script says no sessions were found, explain that Claude Code deletes sessions older than 30 days by default, and that raising `cleanupPeriodDays` in `~/.claude/settings.json` (on Windows, `%USERPROFILE%\.claude\settings.json`), for example to `400`, keeps the full year next time.

### 6. Reply

Short, in the person's language:

- 3 or 4 highlights from what the script printed (without the cost if they hid it);
- the output folder, and that it opened in their browser (click or right arrow to advance);
- if there is a video, where `video.mp4` and `card.png` are, ready to share;
- one line: free, unofficial project, not affiliated with Anthropic, at https://github.com/rubenit1/prompts-wrapped.
