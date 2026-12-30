#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Guard the hand-maintained C templates against common unsafe calls.

This is a focused lexical regression check, not a C parser or a substitute
for reviewing expanded C with CodeQL. The templates currently contain no
direct calls to these APIs; ordinary C sources have separate audit tests.
"""

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UNSAFE = ("gets", "strcpy", "strcat", "sprintf", "vsprintf", "tmpnam", "mktemp")
NON_CODE = re.compile(
    r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
    re.DOTALL,
)
# Dollar markers and backslash-newline continuations occur in .Z macros.
CALL = re.compile(
    r"\b(" + "|".join(UNSAFE) + r")(?:\s|\$|\\\n)*\("
)


def unsafe_calls(source):
    # Preserve line numbers while masking comments and string/char literals.
    code = NON_CODE.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), source)
    return [
        (code.count("\n", 0, match.start()) + 1, match[1])
        for match in CALL.finditer(code)
    ]


class TemplateSafetyTests(unittest.TestCase):
    def test_direct_calls_and_macro_continuations(self):
        self.assertEqual(
            unsafe_calls(
                "gets(buf); strcpy (buf, s);\n"
                "sprintf /* gap */ (buf, fmt);\n"
                "strcat $\\\n (buf, s);\n"
                "vsprintf(buf, fmt, ap); tmpnam(buf); mktemp(buf);\n"
            ),
            [(1, "gets"), (1, "strcpy"), (2, "sprintf"), (3, "strcat"),
             (5, "vsprintf"), (5, "tmpnam"), (5, "mktemp")],
        )

    def test_comments_literals_and_other_identifiers(self):
        self.assertEqual(
            unsafe_calls(
                "/* strcpy(buf, s);\n sprintf(buf, fmt); */\n"
                "// gets(buf);\n"
                'report("strcpy(buf, s); \\"quoted\\"");\n'
                "c = '/'; snprintf(buf, sizeof buf, fmt);\n"
                "my_strcpy(buf, s); vsnprintf(buf, n, fmt, ap);\n"
                "sscanf(s, \"%d\", &value);\n"
            ),
            [],
        )

    def test_report_original_line_after_comment(self):
        self.assertEqual(unsafe_calls("/* a\nb */\nstrcpy(a,b);"), [(3, "strcpy")])

    def test_tracked_templates(self):
        paths = subprocess.check_output(
            ["git", "ls-files", "-z", "--", "*.X", "*.Z"], cwd=ROOT
        )
        templates = [ROOT / p.decode() for p in paths.split(b"\0") if p]
        self.assertEqual({p.suffix for p in templates}, {".X", ".Z"})
        failures = []
        for path in templates:
            # C punctuation is ASCII; preserve other legacy bytes without
            # imposing an encoding change on the original source.
            for line, name in unsafe_calls(path.read_text(encoding="latin-1")):
                failures.append(f"{path.relative_to(ROOT)}:{line}: {name}()")
        self.assertFalse(failures, "\n" + "\n".join(failures))
        print(f"Checked {len(templates)} tracked C source templates")


if __name__ == "__main__":
    unittest.main()
