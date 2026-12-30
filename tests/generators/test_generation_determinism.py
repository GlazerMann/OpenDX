#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check repeatable libdx template generation using the real make recipes."""

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIBDX = ROOT / "src/exec/libdx"


def inventory():
    classes = sorted(LIBDX.glob("*.X"))
    rendering = sorted(LIBDX.glob("*.Z"))
    sources = {path.with_suffix(".c").name for path in classes + rendering}
    headers = {path.with_suffix(".h").name for path in classes}
    return classes, rendering, sources, headers


def make_variable(name):
    # These three Automake inventory variables contain literal filenames.
    text = (LIBDX / "Makefile.am").read_text().replace("\\\n", " ")
    match = re.search(rf"^{name}\s*=([^\n]*)$", text, re.MULTILINE)
    if not match:
        raise AssertionError(f"Missing Automake variable {name}")
    filenames = match[1].split()
    if len(set(filenames)) != len(filenames):
        raise AssertionError(f"Duplicate filenames in {name}")
    return set(filenames)


def copy_inputs(destination, templates):
    destination.mkdir()
    for path in [
        *templates, LIBDX / "class", LIBDX / "class.awk", LIBDX / "triangles.h"
    ]:
        shutil.copyfile(path, destination / path.name)


def generate(rules, source, build, targets, jobs, force=False):
    build.mkdir(exist_ok=True)
    command = [
        "make", "-s", "-rR", "-f", str(rules), f"-j{jobs}",
        f"srcdir={source}", "CPP=gcc -E",
    ]
    if force:
        command.append("-B")
    subprocess.run(
        [*command, *targets],
        cwd=build,
        env={**os.environ, "LC_ALL": "C"},
        check=True,
        timeout=60,
    )
    actual = {path.name for path in build.iterdir()}
    if actual != set(targets):
        raise AssertionError(
            f"Unexpected outputs: {sorted(actual - set(targets))}; "
            f"missing: {sorted(set(targets) - actual)}"
        )
    hashes = {}
    for target in targets:
        data = (build / target).read_bytes()
        if not data.strip():
            raise AssertionError(f"Empty generated file: {target}")
        hashes[target] = hashlib.sha256(data).hexdigest()
    return hashes


class GenerationDeterminismTests(unittest.TestCase):
    def test_manifest_covers_all_templates(self):
        classes, rendering, sources, headers = inventory()
        self.assertTrue(classes)
        self.assertTrue(rendering)
        self.assertEqual(make_variable("XFILES"), {p.name for p in classes})
        self.assertEqual(make_variable("built_sources"), sources)
        self.assertEqual(make_variable("built_headers"), headers)

    def test_serial_parallel_and_forced_rebuild_match(self):
        classes, rendering, sources, headers = inventory()
        targets = sorted(sources | headers)
        with tempfile.TemporaryDirectory(prefix="opendx-generation-") as path:
            work = Path(path)
            source_a, source_b = work / "source-a", work / "source-b"
            copy_inputs(source_a, classes + rendering)
            copy_inputs(source_b, classes + rendering)
            # Run the actual generation recipes in separate build trees.
            # No configured OpenDX libraries are needed for preprocessing.
            rules = work / "rules.mk"
            rules.write_text(
                (LIBDX / "local.mk.in").read_text().replace("@CPP@", "$(CPP)"),
                encoding="ascii",
            )
            serial = generate(rules, source_a, work / "serial", targets, 1)
            parallel = generate(
                rules, source_b, work / "parallel", list(reversed(targets)), 8
            )
            rebuilt = generate(
                rules, source_b, work / "parallel", targets, 8, force=True
            )
            for name in targets:
                with self.subTest(output=name):
                    self.assertEqual(serial[name], parallel[name], "parallel output differs")
                    self.assertEqual(serial[name], rebuilt[name], "forced rebuild differs")
        print(f"Verified {len(targets)} generated outputs across serial, parallel and forced builds")


if __name__ == "__main__":
    unittest.main()
