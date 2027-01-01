#!/usr/bin/env python3
# SPDX-License-Identifier: MIT

"""Regression test for the launcher in a minimal Linux environment."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


LAUNCHER = Path(__file__).resolve().parents[2] / "bin" / "dx.in"


class LauncherTests(unittest.TestCase):
    def test_whicharch_without_hostname(self):
        """Architecture discovery must not require a separate hostname utility."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            for command in ("grep", "sed", "uname"):
                target = shutil.which(command)
                self.assertIsNotNone(target, f"Missing required tool: {command}")
                (bin_dir / command).symlink_to(target)
            env = {
                "PATH": str(bin_dir),
                "DXROOT": str(root / "dx"),
                "HOME": str(root),
                "LC_ALL": "C",
            }
            self.assertIsNone(shutil.which("hostname", path=env["PATH"]))
            result = subprocess.run(
                ["/bin/sh", str(LAUNCHER), "-whicharch"],
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertTrue(result.stdout.strip())


if __name__ == "__main__":
    unittest.main()
