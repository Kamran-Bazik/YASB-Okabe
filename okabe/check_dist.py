"""Checks the packed program: names, and that no update address is left in it. Usage: check_dist.py <folder>"""

import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
for name in ("yasb-Okabe.exe", "yasbc.exe", "yasb_themes.exe", "yasb_cloud.exe", "lib/YASBTrayHook.dll", "LICENSE", "OKABE.txt"):
    if not (root / name).is_file():
        raise SystemExit(f"missing: {name}")
if (root / "yasb.exe").exists():
    raise SystemExit("yasb.exe should not be here")

GONE = re.compile(rb"repos/amnweb/yasb/releases|github-meta\.json|msiexec /i .{0,40}yasb", re.IGNORECASE)
NEEDED = (b"JerryWidget", b"LampWidget", b"Updates are off in this", b"https://api.weatherapi.com")
seen = set()
for path in root.rglob("*"):
    if path.is_file():
        data = path.read_bytes()
        if found := GONE.search(data):
            raise SystemExit(f"{path}: still has {found.group()!r}")
        seen.update(word for word in NEEDED if word in data)
if missing := set(NEEDED) - seen:
    raise SystemExit(f"not in the build: {missing}")
print("names and update addresses: ok")
