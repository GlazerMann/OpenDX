import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0"


class OutboardMakeTest(unittest.TestCase):
    def test_parallel_builds_select_distinct_modules(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "lib").mkdir()
            (root / "lib/outboard.c").write_text(
                "extern int USERMODULE(void); int main(void) { return USERMODULE(); }\n"
            )
            for name in ["Hello", "Async", "WatchFile", "WatchSocket"]:
                (root / f"{name.lower()}.c").write_text(f"int m_{name}(void) {{ return 0; }}\n")
            (root / "socket.c").write_text("int helper(void) { return 0; }\n")
            (root / "my_simulation.c").write_text("int main(void) { return 0; }\n")
            shutil.copy(SAMPLES / "outboard/Makefile_linux", root / "Makefile")
            cmd = ["make", "-j8", f"BASE={root}", "LITELIBS=", "all"]
            subprocess.run(cmd, cwd=root, check=True)
            for name in ["hello", "async", "watchfile", "watchsocket", "my_simulation"]:
                subprocess.run([str(root / name)], check=True)
            subprocess.run(cmd, cwd=root, check=True)


if __name__ == "__main__":
    unittest.main()
