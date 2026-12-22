#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class LauncherTest(unittest.TestCase):
    def test_arguments(self):
        template = (Path(__file__).resolve().parents[1] / "modules/dxhdf5.in").read_text()
        with tempfile.TemporaryDirectory(prefix="dx launcher ") as tmp:
            directory = Path(tmp)
            fake = directory / "fake dx"
            fake.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\"\n")
            fake.chmod(0o755)
            launcher = directory / "dxhdf5"
            launcher.write_text(template.replace("@DXEXEC@", str(fake))
                                .replace("@prefix@", str(directory)).replace("@DXARCH@", "linux"))
            launcher.chmod(0o755)
            args = ["with spaces", "", "wild*card"]
            result = subprocess.check_output([str(launcher), *args], text=True)
            self.assertEqual(result.splitlines(), ["-mdf", str(directory / "modules_linux/dxhdf5.mdf"), *args])


if __name__ == "__main__":
    unittest.main()
