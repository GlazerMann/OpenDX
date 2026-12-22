import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0"


class StereoTargetTest(unittest.TestCase):
    def test_camera_output_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib = root / "lib_linux"
            lib.mkdir()
            (lib / "arch.mak").write_text("DXCC = cc\n")
            text = (SAMPLES / "stereo/src/localmk.in").read_text()
            (root / "makefile").write_text(
                text.replace("@DXINST@", str(root)).replace("@DXARCH@", "linux")
            )
            (root / "mycams.c").touch()
            result = subprocess.check_output(
                ["make", "-n", "mycams", "ARCH=linux"], cwd=root, text=True
            )
            self.assertIn("mycams.o -o mycams", result)
            self.assertNotIn("mycams.o -o mymodes", result)


if __name__ == "__main__":
    unittest.main()
