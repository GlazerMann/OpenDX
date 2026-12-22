#!/usr/bin/env python3
"""Exercise the installed dxhdf5 modules through the OpenDX executive."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import h5py
import numpy as np

from generate_fixtures import generate

PREFIX = Path(sys.argv.pop(1)).resolve()
ARCH = subprocess.check_output([str(PREFIX / "bin/dx"), "-whicharch"], text=True).strip()
ROOT = PREFIX / "dx"
EXEC = ROOT / ("bin_" + ARCH) / "dxexec"
MDF = PREFIX / ("modules_" + ARCH) / "dxhdf5.mdf"
NUMBER = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?")


class ImportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def field(self, values, name="grid.h5", dataset="grid", **attrs):
        with h5py.File(self.work / name, "w") as f:
            d = f.create_dataset(dataset, data=values)
            for k, v in attrs.items():
                d.attrs[k] = v

    def species(self, values, **attrs):
        self.field(values, "species.h5", "particles", **attrs)

    def execute(self, script, *, dxdata=".", allow_error=False):
        env = os.environ.copy()
        env.update(DXROOT=str(ROOT), DXEXECROOT=str(ROOT))
        if dxdata is None:
            env.pop("DXDATA", None)
        else:
            env["DXDATA"] = dxdata
        result = subprocess.run(
            [str(EXEC), "-p", "1", "-M", "128", "-F", str(MDF)],
            cwd=self.work, env=env, input=script + "\n",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            timeout=90, check=False,
        )
        if allow_error:
            self.assertGreaterEqual(result.returncode, 0, result.stdout)
        else:
            self.assertEqual(result.returncode, 0, result.stdout)
        return result.stdout

    def values(self, invocation, component="data", **kwargs):
        script = (
            f'f = {invocation};\n'
            f'a = Extract(f, "{component}");\n'
            'Echo("HDF5_CI_VALUES", a);'
        )
        output = self.execute(script, **kwargs)
        lines = [line.split("HDF5_CI_VALUES", 1)[1]
                 for line in output.splitlines() if "HDF5_CI_VALUES" in line]
        self.assertEqual(len(lines), 1, output)
        self.assertNotIn("NULL", lines[0], output)
        return [float(x) for x in NUMBER.findall(lines[0])]

    def test_generated_compressed_grid(self):
        generate(self.work)
        self.assertEqual(self.values('ImportHDF5Field("grid.h5", "integer")'),
                         list(range(12)))

    def test_float_grid(self):
        self.field(np.array([[1, 2], [3, 4]], dtype=np.float32))
        self.assertEqual(self.values('ImportHDF5Field("grid.h5", "grid")'),
                         [1, 2, 3, 4])

    def test_lookup_without_dxdata(self):
        self.field(np.array([[1, 2], [3, 4]], dtype=np.float32))
        self.assertEqual(self.values('ImportHDF5Field("grid.h5")', dxdata=None),
                         [1, 2, 3, 4])

    def test_lookup_in_dxdata(self):
        directory = self.work / "data"
        directory.mkdir()
        self.field(np.array([[1., 2.], [3., 4.]]), "data/grid.h5")
        self.assertEqual(self.values('ImportHDF5Field("grid.h5")', dxdata=str(directory)),
                         [1, 2, 3, 4])

    def test_missing_dataset_reports_error(self):
        self.field(np.array([[1., 2.], [3., 4.]]))
        output = self.execute(
            'f = ImportHDF5Field("grid.h5", "absent"); Echo("UNEXPECTED_SUCCESS", f);', allow_error=True)
        self.assertIn("cannot open dataset", output.lower())

    def test_explicit_nested_dataset(self):
        with h5py.File(self.work / "grid.h5", "w") as f:
            f.create_group("nested").create_dataset("grid", data=np.array([[1., 2.], [3., 4.]]))
        self.assertEqual(self.values('ImportHDF5Field("grid.h5", "/nested/grid")'),
                         [1, 2, 3, 4])

    def test_double_grid(self):
        self.field(np.array([[0.5, 1.25], [2.5, 4.75]], dtype=np.float64))
        self.assertEqual(self.values('ImportHDF5Field("grid.h5")'),
                         [0.5, 1.25, 2.5, 4.75])

    def test_nondivisible_stride(self):
        self.field(np.arange(10, dtype=np.float32).reshape(2, 5))
        self.assertEqual(self.values(
            'ImportHDF5Field("grid.h5", "grid", {0 0}, {2 5}, {1 2})'),
            [0, 2, 4, 5, 7, 9])

    def test_vector_grid_metadata(self):
        self.field(np.array([[[1, 2], [3, 4]], [[5, 6], [7, 8]]], dtype=np.float32),
                   origin=np.array([10, 20], dtype=np.float32),
                   delta=np.array([2, 3], dtype=np.float32))
        self.assertEqual(self.values(
            'ImportHDF5Field("grid.h5", "grid", vectorimport=1)'),
            [1, 2, 3, 4, 5, 6, 7, 8])
        self.assertEqual(self.values(
            'ImportHDF5Field("grid.h5", "grid", vectorimport=1)', "positions"),
            [10, 20, 10, 23, 12, 20, 12, 23])

    def test_integer_grid(self):
        self.field(np.array([[1, -2], [3, 4]], dtype=np.int32))
        self.assertEqual(self.values('ImportHDF5Field("grid.h5")'), [1, -2, 3, 4])

    def test_sampling_endpoints(self):
        self.species(np.array([[0, 1, 2, 3, 4, 5], [6, 7, 8, 9, 10, 11]],
                              dtype=np.float32), numSpatialDims=3)
        self.assertEqual(self.values(
            'ImportHDF5Species("species.h5", "particles", x0min=6, random=0, seed=42)'),
            [9, 10, 11])
        self.assertEqual(self.values(
            'ImportHDF5Species("species.h5", "particles", random=2, seed=42)'),
            [3, 4, 5, 9, 10, 11])

    def test_stride_across_read_blocks(self):
        rows = np.arange(10002, dtype=np.float32)
        data = np.column_stack((rows, rows, rows, rows, rows, rows))
        self.species(data, numSpatialDims=3)
        self.assertEqual(self.values(
            'ImportHDF5Species("species.h5", "particles", stride=10000)'),
            [0, 0, 0, 10000, 10000, 10000])

    def test_particles(self):
        self.species(np.array([[0, 1, 2, 3, 4, 5], [6, 7, 8, 9, 10, 11]],
                              dtype=np.float32), numSpatialDims=3)
        self.assertEqual(self.values('ImportHDF5Species("species.h5")', "positions"),
                         [0, 1, 2, 6, 7, 8])
        self.assertEqual(self.values('ImportHDF5Species("species.h5")'),
                         [3, 4, 5, 9, 10, 11])


if __name__ == "__main__":
    unittest.main()
