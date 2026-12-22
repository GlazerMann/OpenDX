#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check the legacy-help inventory, HTML image references and install manifest."""

import csv
import re
import struct
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OMISSION = (
    r"Graphics\s+omitted\s+from\s+Online\s+Documentation[.,]"
    r"\s+Please\s+see\s+the\s+manual\."
)
HELP_TOKEN = re.compile(r"#!R(\S+)|#!G(\S+)|(" + OMISSION + r")")
BASENAME = re.compile(r"[a-z0-9_-]+\.gif")


class FigureImages(HTMLParser):
    """Collect image sources following each named figure anchor."""

    def __init__(self):
        super().__init__()
        self.current = None
        self.figures = {}
        self.sources = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and (name := attrs.get("name", "")):
            if name.upper().startswith("FIG"):
                self.current = name
                self.figures.setdefault(name, set())
        if tag == "img" and (src := attrs.get("src")):
            if src.startswith("../images/"):
                image = src.removeprefix("../images/")
                self.sources.add(image)
                if self.current is not None:
                    self.figures[self.current].add(image)


def check(root):
    errors = []
    inventory = root / "doc/help-graphics.tsv"
    with inventory.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(
            (line for line in stream if not line.startswith("#")), delimiter="\t"
        )
        rows = list(reader)
    if not rows:
        return ["Empty graphics inventory"]

    install = set(
        re.findall(r"\b[\w-]+\.gif\b", (root / "html/images/Makefile.am").read_text())
    )
    expected = Counter()
    actual = Counter()
    pages = {}
    referenced = set()

    for row in rows:
        file, anchor, page, html_anchor, image = (
            row[k]
            for k in ("help_file", "help_anchor", "html_page", "html_anchor", "image")
        )
        key = (file, anchor)
        if any(k[:2] == key for k in expected):
            errors.append(f"Duplicate inventory entry: {file} {anchor}")
        expected[file, anchor, image] += 1

        if page not in pages:
            parser = FigureImages()
            parser.feed((root / "html/pages" / page).read_text(encoding="latin-1"))
            pages[page] = parser
        figures = pages[page].figures
        if html_anchor not in figures:
            errors.append(f"{page}: missing figure anchor {html_anchor}")
        elif image != "-" and image not in figures[html_anchor]:
            errors.append(f"{page}#{html_anchor}: missing reference to {image}")
        if image != "-":
            referenced.add(image)

    for path in sorted((root / "help").glob("dxall*")):
        if not path.is_file():
            continue
        anchor = None
        for match in HELP_TOKEN.finditer(path.read_text(encoding="latin-1")):
            if match[1]:
                anchor = match[1]
            else:
                actual[path.name, anchor, match[2] or "-"] += 1

    for key, count in (expected - actual).items():
        errors.append(f"Missing native help reference ({count}): {key}")
    for key, count in (actual - expected).items():
        errors.append(f"Unrecorded native help reference ({count}): {key}")

    # Also check local image references in HTML pages beyond the mapped figures.
    for path in sorted((root / "html/pages").glob("*.htm")):
        if path.name not in pages:
            parser = FigureImages()
            parser.feed(path.read_text(encoding="latin-1"))
            pages[path.name] = parser
        referenced.update(pages[path.name].sources)

    for image in sorted(referenced):
        if not BASENAME.fullmatch(image):
            errors.append(f"Unexpected image basename: {image}")
            continue
        path = root / "html/images" / image
        if not path.is_file():
            errors.append(f"Image does not exist: {path.relative_to(root)}")
            continue
        if image not in install:
            errors.append(f"Image is absent from install manifest: {image}")
        with path.open("rb") as stream:
            header = stream.read(10)
        if len(header) != 10 or header[:6] not in (b"GIF87a", b"GIF89a"):
            errors.append(f"Invalid GIF header: {image}")
        else:
            width, height = struct.unpack("<HH", header[6:])
            if not (0 < width <= 2048 and 0 < height <= 2048):
                errors.append(f"Unsupported GIF dimensions: {image}")
    return errors


def main():
    errors = check(ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print("Help graphics inventory, native references and HTML assets are consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
