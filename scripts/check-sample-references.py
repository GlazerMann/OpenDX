#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Validate literal macro and dataset references in bundled visual networks."""
import argparse
import re
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[1] / "dxsamples-4.4.0"
INCLUDE = re.compile(r'^\s*include\s+"([^"]+)"', re.MULTILINE)
IMPORT = re.compile(r'^\s*\w+_Import_\d+_in_1\s*=\s*"([^"]+)"\s*;', re.MULTILINE)


def inspect(root):
    errors = []
    networks = 0
    for directory in ("programs", "tutorial", "macros"):
        for network in sorted((root / directory).glob("*.net")):
            networks += 1
            text = network.read_text(encoding="ascii", errors="surrogateescape")
            for name in INCLUDE.findall(text):
                if not any((base / name).is_file() for base in (network.parent, root / "macros")):
                    errors.append(f"{network.name}: missing macro {name}")
            for name in IMPORT.findall(text):
                # The one bundled external command refers to a sample file;
                # never execute commands while performing static validation.
                if name == "!externalfilter samples/data/external.data":
                    name = "external.data"
                if name.startswith("!"):
                    errors.append(f"{network.name}: unrecognized external command")
                    continue
                if not any((base / filename).is_file()
                           for base in (network.parent, root / "data")
                           for filename in (name, name + ".dx")):
                    errors.append(f"{network.name}: missing dataset {name}")
    return networks, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SAMPLES)
    args = parser.parse_args()
    networks, errors = inspect(args.source)
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked literal data and macro references in {networks} networks")


if __name__ == "__main__":
    main()
