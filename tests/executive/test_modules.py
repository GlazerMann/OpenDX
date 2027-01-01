# SPDX-License-Identifier: MIT
"""Run headless OpenDX module tests against a staged installation."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

from advanced_cases import ADVANCED, ADVANCED_ERRORS
from analysis_cases import ANALYSIS, ANALYSIS_ERRORS
from collection_cases import COLLECTION_CASES
from control_flow_cases import CONTROL_FLOW_CASES, CONTROL_FLOW_ERRORS
from coverage_cases import COVERAGE_CASES
from file_format_cases import FILE_FORMAT_CASES
from geometry_dispatch_cases import GEOMETRY_DISPATCH_CASES
from gridding_cases import GRIDDING_CASES
from high_valence_cases import HIGH_VALENCE_CASES
from signed_byte_cases import SIGNED_BYTE_CASES
from import_path_cases import IMPORT_PATH_CASES, IMPORT_PATH_ERRORS
from interpolation_cases import INTERPOLATION_CASES
from io_variant_cases import IO_VARIANT_CASES, IO_VARIANT_ERRORS
from mesh_operation_cases import MESH_OPERATION_CASES
from numeric_dispatch_cases import NUMERIC_DISPATCH_CASES
from numerical_operation_cases import NUMERICAL_OPERATION_CASES, NUMERICAL_OPERATION_ERRORS
from object_dispatch_cases import OBJECT_DISPATCH_CASES, OBJECT_DISPATCH_ERRORS
from object_operation_cases import OBJECT_CASES, OBJECT_ERRORS
from path_length_cases import PATH_LENGTH_CASES, PATH_LENGTH_ERRORS
from pipeline_cases import PIPELINE, PIPELINE_ERRORS
from rendering_cases import RENDERING_CASES
from representation_cases import REPRESENTATION_CASES, REPRESENTATION_ERRORS
from sequence_text_cases import SEQUENCE_TEXT_CASES, SEQUENCE_TEXT_ERRORS
from spatial_cases import SPATIAL_CASES
from table_palette_cases import TABLE_PALETTE_CASES, TABLE_PALETTE_ERRORS
from topology_variant_cases import TOPOLOGY_VARIANT_CASES, TOPOLOGY_VARIANT_ERRORS
from verification_cases import VERIFICATION_CASES, VERIFICATION_ERRORS
from visual_control_cases import VISUAL_CONTROL_CASES, VISUAL_CONTROL_ERRORS


GRID = 'field = Construct([0 0], [1 1], [2 3], {1 2 3 4 5 6});'
LINE = 'field = Construct([0], [1], [5], {1 2 3 4 5});'
GROUP = 'group = CollectNamed(17, "first", 29, "second", 43, "third");'

def ranked_list_fixture(rank):
    return {"ranked.dx": f"object 1 class array type int rank {rank} shape"
                         + " 1" * rank + " items 2 data follows\n7 11\nend\n"}


SELECT_RANK_SOURCE = 'ranked = Import("ranked.dx", format="dx"); '


# For numeric output, compare every value in order. Use a string expectation
# when the result is text or when the exact array grouping matters.
NUMERIC = [
    ("enumerate by count", 'result = Enumerate(2, 8, 4);', (2, 4, 6, 8)),
    ("enumerate by delta", 'result = Enumerate(1, 7, delta=3);', (1, 4, 7)),
    ("enumerate descending", 'result = Enumerate(7, 1, 4);', (7, 5, 3, 1)),
    ("enumerate fractional", 'result = Enumerate(0.25, 1.0, 4);', (0.25, 0.5, 0.75, 1)),
    ("enumerate vectors", 'result = Enumerate([0 1], [4 5], 3);', "{[0 1] [2 3] [4 5]}"),
    ("compute precedence", 'result = Compute("$0 + $1 * $2", 2, 3, 4);', (14,)),
    ("compute broadcasting", 'result = Compute("$0 + $1", {1 2 3}, 10);', (11, 12, 13)),
    ("compute vector components", 'result = Compute("$0.x - $0.y", [9 4]);', (5,)),
    ("compute comparison", 'result = Compute("$0 > $1", {-1 0 1}, 0);', (0, 0, 1)),
    ("compute transcendental", 'result = Compute("sqrt($0)", {0 2 9});', (0, 2**0.5, 3)),
    ("compute conditional", 'result = Compute("$0 < 0 ? -$0 : $0", {-2 0 3});', (2, 0, 3)),
    ("sort signed integers", 'result = Sort({5 -2 3 5 0});', (-2, 0, 3, 5, 5)),
    ("sort descending floats", 'result = Sort({0.5 2.5 -1.0 0.5}, 1);', (2.5, 0.5, 0.5, -1)),
    ("statistics mean", 'result = Statistics({-3 -1 1 3});', (0,)),
    ("statistics sample deviation and variance",
     'mean, sd, var, lo, hi = Statistics({1 2 3}); result = List(sd, var);', (1, 1)),
    ("statistics extrema",
     'mean, sd, var, lo, hi = Statistics({2 -5 9 2}); result = List(lo, hi);', (-5, 9)),
    ("statistics constant sample",
     'mean, sd, var = Statistics({4 4 4}); result = List(mean, sd, var);', (4, 0, 0)),
    ("histogram bin counts",
     'hist = Histogram({0.25 0.5 1.25 2.25 2.5 2.75}, 3, 0, 3); result = Extract(hist);',
     (2, 1, 3)),
    ("histogram with all samples below range",
     'hist = Histogram({-10 -5}, 2, 0, 2, 0); result = Extract(hist);', (0, 0)),
    ("histogram includes outliers",
     'hist = Histogram({-10 0.5 1.5 10}, 2, 0, 2, 1); result = Extract(hist);', (2, 2)),
    ("histogram excludes mixed scalar outliers",
     'hist = Histogram({-10 0.25 1.25 10}, 2, 0, 2, 0); result = Extract(hist);', (1, 1)),
    ("histogram excludes a value just below the lower bound",
     'hist = Histogram({-0.125 0.25 1.25}, 2, 0, 2, 0); result = Extract(hist);', (1, 1)),
    ("histogram includes both exact range endpoints",
     'hist = Histogram({-0.125 0.0 1.0 2.0 2.125}, 2, 0, 2, 0); result = Extract(hist);', (1, 2)),
    ("histogram defaults to discarding outliers with explicit bounds",
     'hist = Histogram({-10 0.25 1.25 10}, 2, 0, 2); result = Extract(hist);', (1, 1)),
    ("histogram with inferred bounds includes the sample maximum",
     'hist = Histogram({0.0 0.5 1.5 2.0}, 2); result = Extract(hist);', (2, 2)),
    ("histogram sum excludes scalar outliers",
     'hist = Histogram({-10 0.25 1.25 10}, 2, 0, 2, 0); result = Extract(hist, "sum");', (0.25, 1.25)),
    ("histogram median excludes scalar outliers",
     'hist, result = Histogram({-10 0.25 1.25 10 11}, 2, 0, 2, 0);', (1,)),
    ("histogram vector excludes outliers on any axis",
     'hist = Histogram({[0.25 0.25] [0.25 1.25] [1.25 0.25] [1.25 1.25] [3.0 3.0]},'
     ' [2 2], [0 0], [2 2], [0 0]); result = Extract(hist);', (1, 1, 1, 1)),
    ("histogram vector scalar bounds and flag exclude outliers",
     'hist = Histogram({[0.25 0.25] [1.25 1.25] [-1.0 0.25] [0.25 3.0]},'
     ' 2, 0, 2, 0); result = Extract(hist);', (1, 0, 0, 1)),
    ("histogram vector includes x outliers but excludes y outliers",
     'hist = Histogram({[-1.0 0.25] [-2.0 0.75] [3.0 1.25] [0.25 -1.0] [1.25 3.0] [1.25 0.25]},'
     ' [2 2], [0 0], [2 2], [1 0]); result = Extract(hist);', (2, 0, 1, 1)),
    ("histogram vector excludes x outliers but includes y outliers",
     'hist = Histogram({[-1.0 0.25] [-2.0 0.75] [3.0 1.25] [0.25 -1.0] [1.25 3.0] [1.25 0.25]},'
     ' [2 2], [0 0], [2 2], [0 1]); result = Extract(hist);', (1, 0, 1, 1)),
    ("histogram vector excludes all points when one axis is outside",
     'hist = Histogram({[3.0 0.25] [3.0 1.25]}, [2 2], [0 0], [2 2], [0 1]);'
     ' result = Extract(hist);', (0, 0, 0, 0)),
    ("histogram vector with constant first axis counts each sample once",
     'hist = Histogram({[1.25 0.25] [1.25 1.25]}, [2 2], [0 0], [2 2], 0);'
     ' result = Extract(hist);', (0, 0, 1, 1)),
    ("histogram constant vectors occupy exactly one multidimensional bin",
     'hist = Histogram({[1.25 1.25] [1.25 1.25]}, [2 2], [0 0], [2 2], 0);'
     ' result = Extract(hist);', (0, 0, 0, 2)),
    ("histogram constant vectors excluded on one axis leave every bin empty",
     'hist = Histogram({[1.25 3.0] [1.25 3.0]}, [2 2], [0 0], [2 2], [1 0]);'
     ' result = Extract(hist);', (0, 0, 0, 0)),
    ("histogram clamps wholly outlying vectors into the correct corner",
     'hist = Histogram({[-1.0 3.0] [-2.0 4.0]}, [2 2], [0 0], [2 2], 1);'
     ' result = Extract(hist);', (0, 2, 0, 0)),
    ("histogram vector sum includes only accepted data",
     'hist = Histogram({[0.25 0.5] [1.25 1.5] [3.0 3.0]}, [2 2], [0 0], [2 2], 0);'
     ' result = Extract(hist, "sum");', (0.25, 0.5, 0, 0, 0, 0, 1.25, 1.5)),
    ("histogram vector median for clipped constant-axis data",
     'hist, result = Histogram({[-2.0 7.0] [-1.0 8.0]}, [2 2], [0 0], [6 6], 1);', (1.5, 4.5)),
    ("histogram constant 3D vectors occupy the correct non-square bin",
     'hist = Histogram({[1.25 2.25 0.25] [1.25 2.25 0.25]},'
     ' [2 3 2], [0 0 0], [2 3 2], 0); result = Extract(hist);',
     (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0)),
    ("histogram constant vector sum belongs to the same bin as its count",
     'hist = Histogram({[1.25 1.5] [1.25 1.5]}, [2 2], [0 0], [2 2], 0);'
     ' result = Extract(hist, "sum");', (0, 0, 0, 0, 0, 0, 2.5, 3)),
    ("histogram ignores invalid field positions even with outlier inclusion",
     'f = Construct([0], [1], [4], {-2.0 0.25 1.25 3.0});'
     ' selected = Include(f, 0, 2, cull=0); hist = Histogram(selected, 2, 0, 2, 1);'
     ' result = Extract(hist);', (1, 1)),
]

STRUCTURE = [
    ("select rank 16", SELECT_RANK_SOURCE +
     'selected = Select(ranked,1); result = Inquire(selected,"rank");',
     (16,), ranked_list_fixture(16)),
    ("omit from rank 16", SELECT_RANK_SOURCE +
     'selected = Select(ranked,1,1); result = Inquire(selected,"rank");',
     (16,), ranked_list_fixture(16)),
    ("select default first item", 'result = Select({7 11 19});', (7,)),
    ("select indices in requested order", 'result = Select({10 20 30 40}, {3 1 3});', (40, 20, 40)),
    ("select except indices", 'result = Select({10 20 30 40}, {2 0}, 1);', (20, 40)),
    ("select strings", 'result = Select({"alpha" "beta" "gamma"}, 1);', "beta"),
    ("select group member by name", GROUP + ' result = Select(group, "third");', (43,)),
    ("select group member by index", GROUP + ' result = Select(group, 1);', (29,)),
    ("select except group members", GROUP + ' part = Select(group, "second", 1);'
     ' a = Select(part, 0); b = Select(part, 1); result = List(a, b);', (17, 43)),
    ("append named group member", GROUP + ' newgroup = Append(group, 59, "fourth");'
     ' result = Select(newgroup, "fourth");', (59,)),
    ("replace group member", GROUP + ' newgroup = ChangeGroupMember(group, "replace", "second", 31);'
     ' result = Select(newgroup, "second");', (31,)),
    ("delete group member", GROUP + ' newgroup = ChangeGroupMember(group, "delete", "second");'
     ' result = Select(newgroup, 1);', (43,)),
    ("collect series", 'series = CollectSeries(11, 0.5, 19, 2.0); result = Select(series, 1);', (19,)),
    ("switch uses one-based selector", 'result = Switch(2, 11, 13, 17);', (13,)),
    ("attribute text", 'obj = Options(10, "label", "temperature"); result = Attribute(obj, "label");',
     "temperature"),
    ("attribute number", 'obj = Options(10, "label", "temperature", "weight", 4);'
     ' result = Attribute(obj, "weight");', (4,)),
    ("format text and integer", 'result = Format("%s:%04d", "sample", 7);', "sample:0007"),
    ("format float and percent", 'result = Format("%.2f%%", 12.5);', "12.50%"),
    ("parse multiple numbers", 'i, x = Parse("7:2.5", "%d:%f"); result = List(i, x);', (7, 2.5)),
    ("parse text", 'result = Parse("alpha beta", "%s");', "alpha"),
]

FIELDS = [
    ("construct field dimensions", GRID + ' result = Inquire(field, "positions grid counts");', (2, 3)),
    ("construct position count", GRID + ' result = Inquire(field, "positions counts");', (6,)),
    ("construct connection count", GRID + ' result = Inquire(field, "connections counts");', (2,)),
    ("construct explicit positions",
     'field = Construct({[2 3] [5 7] [11 13]}, data={4 8 16});'
     ' result = Extract(field, "positions");', "{[2 3] [5 7] [11 13]}"),
    ("extract scalar data", GRID + ' result = Extract(field);', (1, 2, 3, 4, 5, 6)),
    ("verify populated field", GRID + ' checked = Verify(field); result = Inquire(checked, "is empty");', (0,)),
    ("statistics over field", GRID + ' result = Statistics(field);', (3.5,)),
    ("slice regular field", GRID + ' row = Slice(field, "x", 1); result = Extract(row);', (4, 5, 6)),
    ("transpose regular grid", GRID + ' swapped = Transpose(field, {1 0});'
     ' result = Extract(swapped, "positions");', "{[0 0] [1 0] [2 0] [0 1] [1 1] [2 1]}"),
    ("transpose preserves data association", GRID + ' swapped = Transpose(field, {"y" "x"});'
     ' result = Extract(swapped);', (1, 2, 3, 4, 5, 6)),
    ("include values within range", LINE + ' filtered = Include(field, 2, 4); result = Extract(filtered);', (2, 3, 4)),
    ("exclude values within range", LINE + ' filtered = Include(field, 1, 2, 1); result = Extract(filtered);', (3, 4, 5)),
    ("categorize sorted lookup",
     'field = Construct([0], [1], [5], {20 10 20 30 10});'
     ' cat = Categorize(field); result = Extract(cat, "data lookup");', (10, 20, 30)),
    ("categorize unsorted lookup",
     'field = Construct([0], [1], [5], {20 10 20 30 10});'
     ' cat = Categorize(field, "data", 0); result = Extract(cat, "data lookup");', (20, 10, 30)),
    ("categorical counts", 'field = Construct([0], [1], [5], {0 1 0 2 1});'
     ' counts = CategoryStatistics(field, "count", lookup=3); result = Extract(counts);', (2, 2, 1)),
    ("DX text round trip", GRID + ' Export(field, "grid.dx", "dx text follows");'
     ' grid = Import("grid.dx", format="dx"); checked = Verify(grid); result = Extract(checked);',
     (1, 2, 3, 4, 5, 6)),
    ("DX binary round trip", GRID + ' Export(field, "grid.dx", "dx binary follows");'
     ' grid = Import("grid.dx", format="dx"); result = Extract(grid, "positions");',
     "{[0 0] [0 1] [0 2] [1 0] [1 1] [1 2]}"),
]

ERRORS = [
    ("select rejects rank 17", SELECT_RANK_SOURCE + 'result = Select(ranked,1);',
     r"Select.*list rank cannot exceed 16", ranked_list_fixture(17)),
    ("omit rejects rank 17", SELECT_RANK_SOURCE + 'result = Select(ranked,1,1);',
     r"Select.*list rank cannot exceed 16", ranked_list_fixture(17)),
    ("select unknown member", GROUP + ' result = Select(group, "absent");', r"Select.*absent"),
    ("select out-of-range index", 'result = Select({10 20}, 2);', r"Select.*between 0 and 1"),
    ("transpose invalid dimension", GRID + ' result = Transpose(field, {"x" "q"});',
     r"Transpose.*bad dimension letter"),
    ("unknown inquiry", 'result = Inquire(1, "unknown property");', r"Inquire.*unrecognized inquiry string"),
    ("import missing file", 'result = Import("missing.dx", format="dx");', r"Import.*missing\.dx"),
]

RESULT = "OPENDX_TEST_RESULT"
ERROR_LINE = re.compile(r"^[ \t]*(?:\d+:[ \t]*)?ERROR:[ \t]*(.*)$", re.MULTILINE)


class ExecutiveCase(unittest.TestCase):
    def __init__(self, root, name, script, expected, files=None, artifacts=None, env=None, *, error=False, executable=None):
        super().__init__()
        self.root = root
        self.executable = executable or root / "bin_linux" / "dxexec"
        self.name = name
        self.script = script
        self.expected = expected
        self.files = files or {}
        self.artifacts = artifacts or {}
        self.env = env or {}
        self.error = error

    def __str__(self):
        return self.name

    def runTest(self):
        env = {key: value for key, value in os.environ.items() if not key.startswith("DX")}
        env.update(DXROOT=self.root.as_posix(), DXEXECROOT=self.root.as_posix(), LC_ALL="C")
        env.update(self.env)
        with tempfile.TemporaryDirectory(prefix="opendx-test-") as work:
            for name, contents in self.files.items():
                path = Path(work) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if isinstance(contents, bytes):
                    path.write_bytes(contents)
                else:
                    path.write_text(contents, encoding="utf-8")
            run = subprocess.run(
                [self.executable, "-p", "1", "-M", "128"],
                input=f'{self.script}\nEcho("{RESULT}", result);\n',
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                cwd=work,
                env=env,
                encoding="utf-8",
                errors="replace",
                timeout=30,
                check=False,
            )
            for name, (size, prefix, marker) in self.artifacts.items():
                path = Path(work) / name
                self.assertTrue(path.is_file(), f"Missing output {name}\n{run.stdout}")
                content = path.read_bytes()
                if size is not None:
                    self.assertEqual(len(content), size, name)
                self.assertTrue(content.startswith(prefix), name)
                if marker:
                    self.assertIn(marker, content, name)
        self.assertEqual(run.returncode, 0, run.stdout)
        diagnostics = ERROR_LINE.findall(run.stdout)
        results = re.findall(
            rf"^[ \t]*(?:\d+:[ \t]*)?ECHO:[ \t]*{RESULT}\b[ \t]*(.*)$", run.stdout, re.MULTILINE
        )
        if self.error:
            self.assertEqual(len(diagnostics), 1, run.stdout)
            self.assertRegex(diagnostics[0], self.expected)
            self.assertFalse(any(result.strip() for result in results), run.stdout)
            return

        self.assertEqual(diagnostics, [], run.stdout)
        self.assertEqual(len(results), 1, run.stdout)
        actual = results[0].strip()
        if isinstance(self.expected, str):
            actual = re.sub(r"\{\s+", "{", actual)
            actual = re.sub(r"\s+}", "}", actual)
            self.assertEqual(" ".join(actual.split()), self.expected, run.stdout)
            return

        values = actual.translate(str.maketrans({char: " " for char in "{}[]"})).split()
        self.assertEqual(len(values), len(self.expected), run.stdout)
        for value, expected in zip(values, self.expected):
            self.assertAlmostEqual(float(value), expected, delta=1e-5, msg=run.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="path to the installed dx directory")
    parser.add_argument("--match", action="append", default=[],
                        help="run cases with a name containing any supplied substring")
    args = parser.parse_args()
    root = args.root.resolve()
    candidates = (root / "bin_linux" / "dxexec",
                  root / "bin_mingw" / "dxexec.exe",
                  root / "bin_mingw" / "dxexec")
    executable = next((path for path in candidates if path.is_file()), None)
    if executable is None or not (root / "lib" / "dx.mdf").is_file():
        parser.error(f"{root} must contain an installed dxexec and lib/dx.mdf")

    def selected(case):
        return not args.match or any(word in case[0] for word in args.match)

    successful_cases = (
        NUMERIC + STRUCTURE + FIELDS + ADVANCED + PIPELINE + ANALYSIS
        + COVERAGE_CASES + VERIFICATION_CASES + SPATIAL_CASES
        + NUMERIC_DISPATCH_CASES + COLLECTION_CASES + REPRESENTATION_CASES
        + IMPORT_PATH_CASES + PATH_LENGTH_CASES + INTERPOLATION_CASES
        + MESH_OPERATION_CASES + FILE_FORMAT_CASES + GRIDDING_CASES + RENDERING_CASES
        + CONTROL_FLOW_CASES + IO_VARIANT_CASES + NUMERICAL_OPERATION_CASES
        + OBJECT_CASES + VISUAL_CONTROL_CASES
        + SEQUENCE_TEXT_CASES + TABLE_PALETTE_CASES + TOPOLOGY_VARIANT_CASES
        + GEOMETRY_DISPATCH_CASES + OBJECT_DISPATCH_CASES + HIGH_VALENCE_CASES + SIGNED_BYTE_CASES
    )
    suite = unittest.TestSuite(ExecutiveCase(root, *case, executable=executable)
                               for case in successful_cases if selected(case))
    error_cases = (
        ERRORS + ADVANCED_ERRORS + PIPELINE_ERRORS + ANALYSIS_ERRORS
        + VERIFICATION_ERRORS + REPRESENTATION_ERRORS + IMPORT_PATH_ERRORS + PATH_LENGTH_ERRORS
        + CONTROL_FLOW_ERRORS + IO_VARIANT_ERRORS + NUMERICAL_OPERATION_ERRORS
        + OBJECT_ERRORS + VISUAL_CONTROL_ERRORS
        + SEQUENCE_TEXT_ERRORS + TABLE_PALETTE_ERRORS + TOPOLOGY_VARIANT_ERRORS
        + OBJECT_DISPATCH_ERRORS
    )
    suite.addTests(ExecutiveCase(root, *case, error=True, executable=executable)
                   for case in error_cases if selected(case))
    if not suite.countTestCases():
        parser.error("no executive test cases matched")
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
