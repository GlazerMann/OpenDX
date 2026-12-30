#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check real libdx outputs and compile isolated diagnostic/coverage probes."""
import difflib
import itertools
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

LIB = Path(__file__).resolve().parents[2] / "src/exec/libdx"
CC = os.environ.get("CC", "gcc")


def generate(build, src, mode, targets, jobs=4):
    build.mkdir(exist_ok=True)
    rules = (LIB / "local.mk.in").read_text().replace("@CPP@", CC + " -E")
    (build / "local.mk").write_text(rules.replace("@DX_TEMPLATE_LINES@", mode))
    subprocess.run(["make", "-s", "-B", "-f", "local.mk", f"-j{jobs}",
                    f"srcdir={src}", *targets], cwd=build, check=True, timeout=60)
    return {name: (build / name).read_bytes() for name in targets}


# Only the multi-pass templates showed different indentation with Clang.
MULTIPASS = {"quad.c", "triangle.c"}
MAPPING = re.compile(rb'(?m)^#line [1-9][0-9]* "[\w.]+\.(?:X|Z|h)"\n')
CONTINUATION = re.compile(rb"(?:\\|\?\?/)[ \t]*\r?\n")


def comparable_lines(source, name):
    """Preserve token spelling, boundaries, literals and directive lines.

    Clang's intermediate CPP passes can reindent ordinary output after a
    linemarker. Compare each nonblank line exactly except for leading
    horizontal indentation in the two affected multi-pass sources. This
    is deliberately stricter than general whitespace or token-list
    comparison: spaces within strings, operators, #define adjacency and
    line boundaries remain significant. A line splice can make leading
    indentation significant inside a token or literal, so retain the
    entire physical text if one occurs in those sources.
    """
    lines = source.splitlines()
    if name in MULTIPASS:
        if CONTINUATION.search(source):
            return lines
        return [line.lstrip(b" \t") for line in lines if line.strip()]
    return [line for line in lines if line.strip()]


def difference(before, after, name):
    """Return bounded unified diff of the comparable lines for CI logs."""
    diff = difflib.unified_diff(
        [line.decode("utf-8", errors="backslashreplace") for line in before],
        [line.decode("utf-8", errors="backslashreplace") for line in after],
        fromfile=f"plain/{name}", tofile=f"mapped/{name}", lineterm="",
    )
    excerpt = list(itertools.islice(diff, 101))
    if len(excerpt) > 100:
        excerpt[-1] = "... (diff truncated after 100 lines)"
    return "\n".join(excerpt)


class MappingTests(unittest.TestCase):
    def test_equivalence_allows_only_verified_indentation(self):
        for name in sorted(MULTIPASS):
            with self.subTest(output=name):
                self.assertEqual(
                    comparable_lines(b"    x += 1;\n\n\treturn x;\n", name),
                    comparable_lines(b" x += 1;\n return x;\n", name),
                )
                # Token or content changes must still be rejected, even
                # when a whitespace-insensitive comparison might hide one.
                pairs = [
                    (b"x += 1;\n", b"x + = 1;\n"),
                    (b"x ++;\n", b"x + +;\n"),
                    (b'x = "a  b";\n', b'x = "a b";\n'),
                    (b"#define F(x) x\n", b"#define F (x) x\n"),
                    (b"#define F x\ny;\n", b"#define F x y;\n"),
                    (b'x = "a\\\n  b";\n', b'x = "a\\\n b";\n'),
                    (b"#define F x \\\n\n  y\n", b"#define F x \\\n  y\n"),
                ]
                for before, after in pairs:
                    with self.subTest(before=before, after=after):
                        self.assertNotEqual(comparable_lines(before, name),
                                            comparable_lines(after, name))
        # Keep the stricter existing comparison for every other template.
        self.assertNotEqual(comparable_lines(b"  x;\n", "plane.c"),
                            comparable_lines(b" x;\n", "plane.c"))

    def test_equivalence_diff_reports_changes(self):
        result = difference([b"x = 1;"], [b"x = 2;"], "quad.c")
        self.assertIn("--- plain/quad.c", result)
        self.assertIn("+++ mapped/quad.c", result)
        self.assertIn("-x = 1;", result)
        self.assertIn("+x = 2;", result)

    def test_real_sources(self):
        inputs = sorted(LIB.glob("*.[XZ]"))
        targets = [p.stem + ".c" for p in inputs]
        targets += [p.stem + ".h" for p in inputs if p.suffix == ".X"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plain = generate(root / "plain", LIB, "no", targets)
            mapped = generate(root / "mapped", LIB, "yes", targets)
            serial = generate(root / "serial", LIB, "yes", targets[::-1], 1)
            for name, data in mapped.items():
                with self.subTest(output=name):
                    self.assertTrue(data.strip())
                    self.assertTrue(data == serial[name], name)
                    self.assertNotIn(b"#line ", plain[name])
                    self.assertNotIn(str(LIB).encode(), data)
                    self.assertNotIn(str(root).encode(), data)
                    self.assertRegex(data, rb'(?m)^#line [1-9][0-9]* "[\w.]+\.[XZ]"$')
                    stripped = MAPPING.sub(b"", data)
                    before = comparable_lines(plain[name], name)
                    after = comparable_lines(stripped, name)
                    if before != after:
                        self.fail(f"{name}: generated content differs\n"
                                  + difference(before, after, name))
            array = mapped["arrayClass.c"]
            self.assertIn(b'"objectClass.X"', array)
            lines = (LIB / "arrayClass.X").read_text().splitlines()
            for prefix, declaration in [
                ("SUBCLASS Array ", "struct array_class _dxdarray_class ="),
                ("DEFINESC Pointer GetArrayData", "Pointer _dxfGetArrayData(Array a)"),
            ]:
                number = next(i for i, line in enumerate(lines, 1) if line.startswith(prefix))
                self.assertIn(f'#line {number} "arrayClass.X"\n{declaration}'.encode(), array)

    def test_compiler_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            for name in ("class", "class.awk", "render-lines.awk"):
                shutil.copyfile(LIB / name, src / name)
            (src / "base.X").write_text("/* parent */\n\nUNKNOWN_TYPE parent;\n")
            (src / "child.X").write_text("INCLUDE base.X\n\nUNKNOWN_TYPE child;\n")
            render = ["buffer", "lbshade", "plane", "triangle", "quad"]
            for stem in render:
                (src / (stem + ".Z")).write_text(
                    "#define EXPAND int first; $ UNKNOWN_TYPE second;\n\nEXPAND\n"
                    "\nUNKNOWN_TYPE direct;\n"
                )
            targets = ["child.h", "child.c"] + [stem + ".c" for stem in render]
            build = root / "build"
            generate(build, src, "yes", targets)
            for target in targets:
                with self.subTest(target=target):
                    proc = subprocess.run(
                        [CC, "-x", "c", "-fsyntax-only", target], cwd=build,
                        capture_output=True, text=True, timeout=15,
                    )
                    self.assertNotEqual(proc.returncode, 0)
                    if target.startswith("child"):
                        expected = ["base.X:3:", "child.X:3:"]
                    else:
                        template = Path(target).stem + ".Z"
                        expected = [template + ":3:", template + ":5:"]
                    for marker in expected:
                        self.assertIn(marker, proc.stderr)

    def test_runtime_debug_and_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(LIB / "render-lines.awk", root / "render-lines.awk")
            # Delay these macros until the generated C is compiled.
            (root / "probe.h").write_text(
                '#include <string.h>\n#define FILE_NAME __FILE__\n#define LINE_NO __LINE__\n'
            )
            (root / "plane.Z").write_text(
                'INCLUDE2 "probe.h"\n\nint main(void) {\n'
                '    return LINE_NO != 4 || strcmp(FILE_NAME, "plane.Z");\n}\n'
            )
            generate(root, root, "yes", ["plane.c"])
            coverage = "gcc" in Path(CC).name
            flags = ["--coverage"] if coverage else []
            for cmd in ([CC, "-g", "-O0", *flags, "-c", "plane.c"],
                        [CC, *flags, "plane.o", "-o", "probe"], ["./probe"]):
                subprocess.run(cmd, cwd=root, check=True, timeout=15)
            decoded = subprocess.check_output(
                ["readelf", "--debug-dump=decodedline", "plane.o"], cwd=root, text=True
            )
            self.assertRegex(decoded, r"plane\.Z\s+4\s")
            if coverage:
                subprocess.run(["gcov", "plane.c"], cwd=root, check=True, timeout=15)
                self.assertRegex((root / "plane.Z.gcov").read_text(),
                                 r"(?m)^\s*[1-9]\d*\*?:\s*4:")


if __name__ == "__main__":
    unittest.main()
