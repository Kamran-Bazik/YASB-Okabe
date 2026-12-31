# YASB-Okabe

An **unofficial** portable build of [YASB Reborn](https://github.com/amnweb/yasb) (a status bar for Windows), made from
one pinned upstream commit: `b621d5b81db807ca16f8689858f25625e6d5d678` (v2.1.0).

This repo holds no YASB source, only the build recipe. YASB is MIT, Copyright AmN; its licence is in the zip. The full
source of every build here is upstream at that commit plus `okabe/okabe.patch` and `okabe/look.py`. Not affiliated with
or endorsed by YASB or its author.

## What is different from the official program

- **Updates are off.** It never asks for, downloads or installs a new version. (The optional `update_check` widget, which
  lists winget, Scoop and Windows updates, is still there if you add it to a bar.)
- **Own name and icon colour**: the program is `yasb-Okabe.exe`; its app and tray icon have a teal background (#33D5CA).
  Themes and bar colours are as upstream made them.
- The weather widget uses https, YASB Cloud backups leave out `.env` files, `qt-css-engine` is pinned to one commit, and
  `YASBTrayHook.dll` is built here from its source.
- **Two extra widgets**: `yasb.jerry.JerryWidget` shows the same data as `claude_usage` as a mood and a freshness word,
  with the numbers only in its popup. `yasb.lamp.LampWidget` shows a small lamp from a local file,
  `%LOCALAPPDATA%\JerryLight\state.json`: `{"state": "working|done|needs_input|off", "time": <unix seconds>}`. Green is
  `done`, amber is `needs_input`, anything else, or a state older than an hour, is dim. It only reads that file.

## Use

Unzip and run `Start-YASB-Portable.bat`. It uses the `config` folder beside it (your `config.yaml` and `styles.css`).
`yasb-Okabe.exe` started directly uses `%USERPROFILE%\.config\yasb`. The `jerry-lamp` folder has the config and CSS for
the two widgets. The program is not code-signed, so SmartScreen warns.
