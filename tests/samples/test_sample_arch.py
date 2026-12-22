import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0"


class SampleArchTest(unittest.TestCase):
    def test_configured_arch_before_including_arch_mak(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib = root / "lib_linux"
            lib.mkdir()
            (lib / "arch.mak").write_text("DXARCH = linux\nDXCC = cc\n")
            for directory, template, target, source in [
                ("callmodule", "localmk.in", "Simple", "Simple.c"),
                ("program_guide", "localmk.in", "hello_outboard", "hello.c"),
                ("program_guide", "guidemake.in", "hello_outboard", "hello.c"),
                ("stereo/src", "localmk.in", "mymodes", "mymodes.c"),
            ]:
                with self.subTest(template=f"{directory}/{template}"):
                    text = (SAMPLES / directory / template).read_text()
                    text = text.replace("@DXINST@", str(root)).replace("@DXARCH@", "linux")
                    (root / "makefile").write_text(text)
                    (root / source).touch()
                    if template == "guidemake.in":
                        (root / "outboard.o").touch()
                        (root / "hello.o").touch()
                    subprocess.run(["make", "-n", target], cwd=root, check=True)


if __name__ == "__main__":
    unittest.main()
