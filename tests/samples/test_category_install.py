import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0"


class CategoryInstallTest(unittest.TestCase):
    def test_all_categories_stage_repeat_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "stage with spaces"
            prefix = Path(tmp) / "prefix"
            root = stage / prefix.relative_to("/") / "dx/samples/programs"
            root.mkdir(parents=True)
            categories = sorted((SAMPLES / "programs").glob("*/Makefile.am"))
            self.assertEqual(len(categories), 21)
            for category in categories:
                for path in (SAMPLES / "programs").glob("*"):
                    if path.suffix in {".net", ".cfg"}:
                        (root / path.name).touch()
                cmd = [
                    "make", "-f", str(category), f"top_srcdir={SAMPLES}",
                    f"prefix={prefix}", f"DESTDIR={stage}",
                    "MKDIR_P=mkdir -p", "LN_S=ln -s",
                ]
                subprocess.run([*cmd, "myinstall"], check=True)
                subprocess.run([*cmd, "myinstall"], check=True)
                links = list((root / category.parent.name).iterdir())
                self.assertTrue(links)
                self.assertTrue(all(p.is_symlink() and p.is_file() for p in links))
                keep = root / category.parent.name / "unrelated"
                keep.touch()
                subprocess.run([*cmd, "uninstall-local"], check=True)
                self.assertEqual(list(keep.parent.iterdir()), [keep])
            self.assertFalse(prefix.exists())


if __name__ == "__main__":
    unittest.main()
