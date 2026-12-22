import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/check-sample-references.py"
spec = importlib.util.spec_from_file_location("references", SCRIPT)
references = importlib.util.module_from_spec(spec)
spec.loader.exec_module(references)


class ReferencesTest(unittest.TestCase):
    def test_actual_samples(self):
        count, errors = references.inspect(references.SAMPLES)
        self.assertGreater(count, 150)
        self.assertEqual(errors, [])

    def test_missing_macro_and_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "programs").mkdir()
            (root / "programs/test.net").write_text(
                'include "missing.net"\nmain_Import_1_in_1 = "missing.dx";\n'
            )
            count, errors = references.inspect(root)
            self.assertEqual(count, 1)
            self.assertEqual(len(errors), 2)


if __name__ == "__main__":
    unittest.main()
