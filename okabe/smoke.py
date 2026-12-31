"""Runs the packed program on the build machine with made-up data. Usage: smoke.py <program folder> <output folder>"""

import ctypes
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import psutil
from PIL import ImageGrab

program, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
work = Path(os.environ["RUNNER_TEMP"]) / "yasb-smoke"
config, local = program / "config", work / "local"
config.mkdir()
(local / "YASB").mkdir(parents=True)
(local / "JerryLight").mkdir()
snippets = program / "jerry-lamp"
widgets = (snippets / "config-snippet.yaml").read_text(encoding="utf-8")
(config / "config.yaml").write_text(
    "debug: true\nupdate_check: true\nbars:\n  primary-bar:\n    screens: ['*']\n    dimensions: {width: '100%', height: 32}\n"
    "    widgets:\n      left: [jerry, lamp]\n      center: []\n      right: []\n" + widgets,
    encoding="utf-8",
)
css = "* { font-size: 12px; color: #d4d9eb; font-weight: 600; }\n.yasb-bar { background-color: #191919; }\n"
(config / "styles.css").write_text(css + (snippets / "styles-snippet.css").read_text(encoding="utf-8"), encoding="utf-8")


def usage(five: int, seven: int) -> None:
    now = datetime.now(UTC)
    data = {
        "five": five, "five_raw": five, "five_reset_iso": (now + timedelta(hours=2)).isoformat(),
        "seven": seven, "seven_raw": seven, "seven_reset_iso": (now + timedelta(days=3)).isoformat(),
        "scoped": [], "fetched_at": int(now.timestamp()), "token_expired": False,
    }  # fmt: skip
    (local / "YASB" / "claude_usage_cache.json").write_text(json.dumps(data))


def lamp(state: str) -> None:
    (local / "JerryLight" / "state.json").write_text(json.dumps({"state": state, "time": int(time.time())}))


def click(x: int, y: int) -> None:
    user32 = ctypes.windll.user32
    user32.SetCursorPos(x, y)
    time.sleep(0.3)
    user32.mouse_event(2, 0, 0, 0, 0)
    time.sleep(0.1)
    user32.mouse_event(4, 0, 0, 0, 0)


def bar_process() -> psutil.Process | None:
    return next((p for p in psutil.process_iter(["name"]) if p.info["name"] == "yasb-Okabe.exe"), None)


remote: set[str] = set()


def wait(seconds: float) -> None:
    end = time.time() + seconds
    while time.time() < end:
        process = bar_process()
        if process is None:
            continue
        try:
            for link in process.net_connections("inet"):
                if link.raddr and not link.raddr.ip.startswith(("127.", "::1")):
                    remote.add(f"{link.raddr.ip}:{link.raddr.port}")
        except psutil.Error:
            pass
        time.sleep(0.2)


env = dict(os.environ, LOCALAPPDATA=str(local))
env.pop("YASB_CONFIG_HOME", None)
usage(55, 45)
lamp("done")
subprocess.run(["cmd", "/c", str(program / "Start-YASB-Portable.bat")], env=env, check=True, timeout=30)
wait(20)
if bar_process() is None:
    log = config / "yasb.log"
    print(log.read_text(encoding="utf-8", errors="replace") if log.exists() else "no log")
    raise SystemExit("yasb-Okabe.exe is not running")
ImageGrab.grab().save(out / "screen-1-awake-done.png")
click(60, 18)
wait(3)
ImageGrab.grab().save(out / "screen-2-popup.png")
click(700, 600)
usage(100, 95)
lamp("needs_input")
wait(75)
ImageGrab.grab().save(out / "screen-3-napping-needs-input.png")

update = subprocess.run([program / "yasbc.exe", "update"], env=env, capture_output=True, text=True, timeout=60)
print("yasbc update ->", update.returncode, update.stdout.strip())
subprocess.run([program / "yasbc.exe", "stop"], env=env, timeout=60)
for _ in range(20):
    if bar_process() is None:
        break
    time.sleep(1)
stopped = bar_process() is None
if not stopped:
    bar_process().kill()

log = (config / "yasb.log").read_text(encoding="utf-8", errors="replace")
print(log)
print("remote connections:", sorted(remote) or "none")
problems = [line for line in log.splitlines() if "ERROR" in line or "CRITICAL" in line or "Traceback" in line]
if problems or remote or not stopped or update.returncode != 1 or "Updates are off" not in update.stdout:
    raise SystemExit(f"problems: {problems}, remote: {remote}, stopped: {stopped}")
print("smoke test: ok")
