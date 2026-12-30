#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exercise the libdx template generators without building OpenDX."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIBDX = ROOT / "src/exec/libdx"
CLASS_DIRECTIVE = re.compile(r"^(?:CLASS|SUBCLASS)\s+(\w+)", re.MULTILINE)
TEMPLATE_DIRECTIVE = re.compile(
    r"^(?:INCLUDE|CLASS|SUBCLASS|DEFINES\w*|IMPLEMENTS)\s", re.MULTILINE
)
RENDER_ENTRY_POINTS = {
    "buffer": "_dxf_InitBuffer",
    "lbshade": "_dxfShade",
    "plane": "_dxf_CompositePlane",
    "quad": "_dxf_Quad",
    "triangle": "_dxf_Triangle",
}


def generate_class(source, template, mode, build):
    return subprocess.check_output(
        ["sh", str(LIBDX / "class"), mode, str(template)],
        cwd=build,
        env={**os.environ, "srcdir": str(source), "class_srcdir": str(source)},
        timeout=20,
        text=True,
    )


class SourceGeneratorTests(unittest.TestCase):
    def test_all_class_templates(self):
        with tempfile.TemporaryDirectory(prefix="opendx-class-") as path:
            build = Path(path)
            templates = sorted(LIBDX.glob("*.X"))
            self.assertTrue(templates)
            for template in templates:
                with self.subTest(template=template.name):
                    classes = CLASS_DIRECTIVE.findall(template.read_text(encoding="latin-1"))
                    self.assertTrue(classes)
                    header = generate_class(LIBDX, template, "-h", build)
                    source = generate_class(LIBDX, template, "-c", build)
                    for output in (header, source):
                        self.assertIn("Automatically generated", output)
                        self.assertIsNone(TEMPLATE_DIRECTIVE.search(output))
                    for cls in classes:
                        vector = f"_dxd{cls.lower()}_class"
                        self.assertRegex(header, rf"\bextern struct \w+ {vector};")
                        self.assertNotRegex(header, rf"\b{vector}\s*=")
                        self.assertEqual(
                            len(re.findall(rf"\b{vector}\s*=", source)), 1
                        )
                        self.assertIn(f"DXGet{cls}Class(", source)
                    # A class's included ancestors have declarations only;
                    # each vector definition must belong to this input.
                    defined = set(re.findall(r"\b(_dxd\w+_class)\s*=", source))
                    self.assertEqual(
                        defined, {f"_dxd{cls.lower()}_class" for cls in classes}
                    )

    def test_generated_dispatch_compiles_and_runs(self):
        # A small, original fixture exercises the real generator independently
        # of libdx headers, X11 and configured library dependencies.
        with tempfile.TemporaryDirectory(prefix="opendx-dispatch-") as path:
            build = Path(path)
            shutil.copyfile(LIBDX / "class.awk", build / "class.awk")
            (build / "root.X").write_text(
                """#include <stddef.h>
typedef enum { CLASS_MIN, CLASS_ROOT, CLASS_CHILD, CLASS_GRAND } Class;
typedef int Error;
typedef void *Pointer;
#define ERROR 0
#define ERROR_BAD_PARAMETER 1
typedef struct root *Root;
typedef struct child *Child;
typedef struct grand *Grand;
void DXSetError(int code, const char *format, ...);
Class DXGetRootClass(Root);
CLASS Root
DEFINES Error Ping(Root, int)
DEFINES Error Missing(Root)
DEFINES Pointer Maybe(Root)
IMPLEMENTS Ping
struct root { struct root_class *class; };
""", encoding="ascii")
            (build / "child.X").write_text(
                """INCLUDE root.X
SUBCLASS Child OF Root
DEFINES Error ChildOnly(Child, int)
IMPLEMENTS Ping ChildOnly
Class DXGetChildClass(Child);
struct child { struct root parent; };
""", encoding="ascii")
            (build / "grand.X").write_text(
                """INCLUDE child.X
SUBCLASS Grand OF Child
IMPLEMENTS ChildOnly
Class DXGetGrandClass(Grand);
struct grand { struct child parent; };
""", encoding="ascii")
            for stem in ("root", "child", "grand"):
                for mode, suffix in (("-c", ".c"), ("-h", ".h")):
                    output = generate_class(build, build / (stem + ".X"), mode, build)
                    (build / (stem + suffix)).write_text(output, encoding="ascii")

            (build / "probe.c").write_text(
                """#include <assert.h>
#include "grand.h"
static int errors;
void DXSetError(int code, const char *format, ...) {
    assert(code == ERROR_BAD_PARAMETER);
    (void)format;
    ++errors;
}
Error _dxfRoot_Ping(Root o, int n) { assert(o); return n + 10; }
Error _dxfChild_Ping(Child o, int n) { assert(o); return n + 20; }
Error _dxfChild_ChildOnly(Child o, int n) { assert(o); return n + 30; }
Error _dxfGrand_ChildOnly(Grand o, int n) { assert(o); return n + 40; }

int main(void) {
    struct root r = { &_dxdroot_class };
    struct child c = {{ (struct root_class *)&_dxdchild_class }};
    struct grand g = {{{ (struct root_class *)&_dxdgrand_class }}};
    assert(_dxfPing(&r, 1) == 11);
    assert(_dxfPing((Root)&c, 1) == 21);
    assert(_dxfPing((Root)&g, 1) == 21);
    assert(_dxfChildOnly(&c, 1) == 31);
    assert(_dxfChildOnly((Child)&g, 1) == 41);
    assert(DXGetRootClass(&r) == CLASS_ROOT);
    assert(DXGetRootClass((Root)&c) == CLASS_CHILD);
    assert(DXGetRootClass((Root)&g) == CLASS_CHILD);
    assert(DXGetChildClass((Child)&g) == CLASS_GRAND);
    assert(DXGetChildClass(&c) == CLASS_CHILD);
    assert(DXGetGrandClass(&g) == CLASS_GRAND);
    assert(DXGetRootClass(NULL) == CLASS_MIN);
    assert(DXGetChildClass(NULL) == CLASS_MIN);
    assert(DXGetGrandClass(NULL) == CLASS_MIN);
    assert(_dxfPing(NULL, 1) == ERROR);
    assert(_dxfChildOnly(NULL, 1) == ERROR);
    assert(_dxfMissing((Root)&g) == ERROR);
    assert(_dxfMaybe((Root)&g) == NULL);
    assert(errors == 2);
    return 0;
}
""", encoding="ascii")
            subprocess.run(
                ["gcc", "-std=gnu11", "-O0", "root.c", "child.c", "grand.c",
                 "probe.c", "-o", "probe"],
                cwd=build, check=True, timeout=20,
            )
            subprocess.run([str(build / "probe")], cwd=build, check=True, timeout=10)

    def test_rendering_recipes(self):
        with tempfile.TemporaryDirectory(prefix="opendx-render-") as path:
            build = Path(path)
            # Substitute only the configured preprocessor; run the actual
            # make recipes instead of maintaining a duplicate implementation.
            (build / "rules.mk").write_text(
                (LIBDX / "local.mk.in").read_text().replace("@CPP@", "$(CPP)"),
                encoding="ascii",
            )
            targets = [name + ".c" for name in RENDER_ENTRY_POINTS]
            self.assertEqual(
                {p.stem for p in LIBDX.glob("*.Z")}, set(RENDER_ENTRY_POINTS)
            )
            subprocess.run(
                ["make", "-s", "-f", "rules.mk", f"srcdir={LIBDX}", "CPP=gcc -E",
                 *targets],
                cwd=build, check=True, timeout=30,
            )
            for stem, entry_point in RENDER_ENTRY_POINTS.items():
                with self.subTest(template=stem):
                    content = (build / (stem + ".c")).read_text()
                    self.assertIn("#include <dxconfig.h>", content)
                    self.assertRegex(content, rf"\b{entry_point}\s*\(")
                    self.assertNotRegex(content, r"\b(?:INCLUDE|DEFINE)[123]\b")
                    self.assertNotIn("$", content)
            self.assertEqual(
                {p.name for p in build.iterdir()}, {"rules.mk", *targets}
            )


if __name__ == "__main__":
    unittest.main()
