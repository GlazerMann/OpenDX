import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/check-sample-manifest.py"
spec = importlib.util.spec_from_file_location("manifest", SCRIPT)
manifest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manifest)


class ManifestTest(unittest.TestCase):
    def test_real_source(self):
        count, errors = manifest.check(manifest.SAMPLES)
        self.assertGreater(count, 500)
        self.assertEqual(errors, [])

    def test_missing_install_reports_files_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, errors = manifest.check(manifest.SAMPLES, Path(tmp))
            self.assertTrue(any("missing installed file" in error for error in errors))
            self.assertTrue(any("invalid installed link" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
