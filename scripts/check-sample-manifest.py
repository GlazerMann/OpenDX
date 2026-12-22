#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Validate the main sample data lists and their installed copies."""
import argparse
import re
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[1] / "dxsamples-4.4.0"
DATA_DIRS = ("programs", "data", "macros", "scripts", "tutorial")


def variables(path):
    result = {}
    for line in path.read_text().replace(chr(92) + "\n", " ").splitlines():
        match = re.fullmatch(r"([A-Za-z0-9_]+)\s*(\+?=)\s*(.*)", line)
        if match:
            if match[2] == "+=":
                result.setdefault(match[1], []).extend(match[3].split())
            else:
                result[match[1]] = match[3].split()
    return result


def expand(name, values, stack=()):
    if name in stack:
        raise ValueError(f"recursive variable: {name}")
    for token in values[name]:
        ref = re.fullmatch(r"\$\(([A-Za-z0-9_]+)\)", token)
        if ref:
            yield from expand(ref[1], values, (*stack, name))
        else:
            yield token


def check(source, installed=None):
    errors = []
    program_files = set()
    count = 0
    for directory in DATA_DIRS:
        files = list(expand("data_DATA", variables(source / directory / "Makefile.am")))
        if len(set(files)) != len(files):
            errors.append(f"{directory}: duplicate manifest entry")
        if directory == "programs":
            program_files = set(files)
        for name in files:
            relative = Path(directory) / name
            if not (source / relative).is_file():
                errors.append(f"missing source: {relative}")
            if installed is not None and not (installed / relative).is_file():
                errors.append(f"missing installed file: {relative}")
            count += 1
    for category in sorted((source / "programs").glob("*/Makefile.am")):
        names = list(expand("LINKLIST", variables(category)))
        for name in names:
            rel = Path("programs") / category.parent.name / name
            if name not in program_files:
                errors.append(f"unlisted target: {rel}")
            if installed is not None:
                link = installed / rel
                if not link.is_symlink() or not link.is_file() or link.readlink() != Path("..") / name:
                    errors.append(f"invalid installed link: {rel}")
    return count, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SAMPLES)
    parser.add_argument("--installed", type=Path, help="installed dx/samples directory")
    args = parser.parse_args()
    count, errors = check(args.source, args.installed)
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Verified {count} sample manifest entries and all category links")


if __name__ == "__main__":
    main()
