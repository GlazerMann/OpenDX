#!/usr/bin/env python3
"""Reject newly introduced, plainly discarded scanf-family calls.

This lightweight check recognizes standalone expression statements. It does
not replace compiler diagnostics or CodeQL's control-flow-based analysis.
"""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCANF = {"scanf", "sscanf", "fscanf", "vscanf", "vsscanf", "vfscanf"}
SOURCE_SUFFIXES = {".c", ".C", ".cc", ".cpp", ".cxx", ".h", ".H", ".hpp", ".X", ".Z"}

TOKEN = re.compile(
    r'(?P<comment>//[^\n]*|/\*.*?\*/)'
    r'|(?P<raw>(?:u8|u|U|L)?R"(?P<delim>[^ ()\\\t\r\n]{0,16})\(.*?\)(?P=delim)")'
    r'|(?P<literal>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<identifier>[A-Za-z_][A-Za-z_0-9]*)'
    r'|(?P<other>\S)',
    re.DOTALL,
)
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def discarded_scanf_lines(source):
    """Yield line numbers of standalone, directly discarded calls."""
    tokens = []
    line = 1
    previous_end = 0
    for match in TOKEN.finditer(source):
        line += source.count("\n", previous_end, match.start())
        if match.lastgroup != "comment":
            tokens.append((match.group(), line))
        line += match.group().count("\n")
        previous_end = match.end()
    for i, (token, line) in enumerate(tokens):
        if token not in SCANF or i + 1 >= len(tokens) or tokens[i + 1][0] != "(":
            continue
        if i and tokens[i - 1][0] not in {"{", "}", ";", "else"}:
            continue
        depth = 0
        for j in range(i + 1, len(tokens)):
            symbol = tokens[j][0]
            if symbol == "(":
                depth += 1
            elif symbol == ")":
                depth -= 1
                if depth == 0:
                    if j + 1 < len(tokens) and tokens[j + 1][0] == ";":
                        yield line
                    break


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="PR base commit or ref")
    args = parser.parse_args()
    # Scope the check to code introduced by this change; don't fail on
    # untouched legacy code or comments merely mentioning scanf.
    base = git("merge-base", args.base, "HEAD").decode().strip()
    changed = git("diff", "--name-only", "-z", "--no-renames", "--diff-filter=AM",
                  base, "HEAD", "--", "src", "dxsamples")
    failures = 0
    for raw_path in changed.split(b"\0"):
        if not raw_path:
            continue
        path = raw_path.decode("utf-8", errors="surrogateescape")
        if Path(path).suffix not in SOURCE_SUFFIXES:
            continue
        diff = git("diff", "--no-ext-diff", "--no-renames", "--unified=0",
                   base, "HEAD", "--", path).decode("utf-8", errors="replace")
        added = set()
        for line in diff.splitlines():
            match = HUNK.match(line)
            if match:
                first = int(match[1])
                count = int(match[2]) if match[2] is not None else 1
                added.update(range(first, first + count))
        source = git("show", f"HEAD:{path}").decode("utf-8", errors="replace")
        for line in discarded_scanf_lines(source):
            if line in added:
                print(f"{path}:{line}: check the scanf-family return value")
                failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
