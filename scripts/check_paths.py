# SPDX-License-Identifier: MIT
import subprocess
import unicodedata
from pathlib import Path

seen = {}
for raw in subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")[:-1]:
    p = Path(raw.decode())
    for part in (p, *p.parents):
        key = unicodedata.normalize("NFC", str(part)).casefold()
        if seen.setdefault(key, part) != part:
            raise SystemExit(f"Collision: {part} and {seen[key]}")
        if part.name.startswith("._") or part.name == ".DS_Store":
            raise SystemExit(f"Metadata: {part}")
    if p.parts[0] in (".github", "scripts", "tests", "py-opendx"):
        if not str(p).isascii() or any(c.isspace() for c in str(p)):
            raise SystemExit(f"Nonportable path: {p}")
        if p.is_symlink():
            continue
        if p.parts[0] == "py-opendx" or p.suffix in (".py", ".sh", ".yml", ".yaml"):
            data = p.read_text(encoding="utf8")
            if data.startswith("\ufeff") or data != unicodedata.normalize("NFC", data):
                raise SystemExit(f"Check BOM or NFC: {p}")
