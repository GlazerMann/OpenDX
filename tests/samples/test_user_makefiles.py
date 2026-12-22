import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0"


class UserMakefilesTest(unittest.TestCase):
    def test_configured_templates_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib = root / "lib_linux"
            lib.mkdir()
            (lib / "arch.mak").write_text(
                "DXCC=cc\nDX_RTL_LDFLAGS=-fPIC -shared\nDX_RTL_DXENTRY=-eDXEntry\n"
            )
            (root / "lib").mkdir()
            (root / "lib/outboard.c").touch()
            for name in ("add", "makex", "hello"):
                (root / f"{name}.c").touch()
            for name in ("user_inboard", "user_loadable", "hello_loadable"):
                (root / f"{name}.mdf").touch()
            for name, target in [
                ("user_inboard_make", "dxexec"),
                ("user_loadable_make", "all"),
                ("user_outboard_make", "hello"),
            ]:
                template = (SAMPLES / f"user/{name}.in").read_text()
                (root / "makefile").write_text(template.replace("@DXINST@", str(root)).replace("@DXARCH@", "linux"))
                subprocess.run(["make", "-n", "-j4", target], cwd=root, check=True)


if __name__ == "__main__":
    unittest.main()
