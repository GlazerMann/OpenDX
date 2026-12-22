import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0"


class ExternalFilterTest(unittest.TestCase):
    def test_bundled_data_and_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exe = root / "externalfilter"
            subprocess.run(
                [os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Wextra", "-Werror",
                 str(SAMPLES / "data/externalfilter.c"), "-o", str(exe)],
                check=True,
            )
            data = root / "dx with spaces" / "samples/data"
            data.mkdir(parents=True)
            sample = data / "external.data"
            shutil.copy(SAMPLES / "data/external.data", sample)
            result = subprocess.check_output([str(exe), str(sample)], text=True)
            self.assertIn("gridpositions counts 5 5 5", result)
            values = result.split("items 125 data follows\n")[1].split("attribute")[0].split()
            self.assertEqual([float(v) for v in values], [float(v) for v in sample.read_text().split()[9:]])
            env = {**os.environ, "DXEXECROOT": str(data.parents[1])}
            installed = subprocess.check_output(
                [str(exe), "samples/data/external.data"], cwd=root, text=True, env=env,
            )
            self.assertEqual(installed, result)
            for bad in ["", "2 2 2 0 0 0 1 1 1 1", "2 2 2 0 0 0 1 1 1 nan"]:
                sample.write_text(bad)
                self.assertNotEqual(subprocess.run([str(exe), str(sample)], capture_output=True).returncode, 0)
            self.assertNotEqual(subprocess.run([str(exe), str(root / "missing")], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
