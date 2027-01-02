#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exercise X11 Display, including a hardware request, on a GLX-less X server."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile

from rendering_cases import scene


def main():
    root = Path(sys.argv[1]).resolve()
    if not os.environ.get("DISPLAY"):
        sys.exit("Run this test with xvfb-run.")
    env = dict(os.environ, DXROOT=str(root), DXEXECROOT=str(root))
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work / "scene.dx").write_text(
            scene("regular quads", "positions", "float"), encoding="ascii"
        )
        for mode in ("software", "hardware"):
            # The hardware request should warn and still display the image
            # through the software renderer. Use the normal X11 window path.
            script = f'''
object = Import("scene.dx", format="dx");
camera = Camera([4 2 0], [4 2 10], 3, 16, 1.0);
object = Options(object, "rendering mode", "{mode}");
Display(object, camera, "X");
Echo("SOFTWARE_DISPLAY_DONE");
'''
            result = subprocess.run(
                [str(root / "bin_linux/dxexec"), "-p", "1", "-M", "256"],
                input=script, cwd=work, env=env, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                timeout=60, check=False,
            )
            print(result.stdout, flush=True)
            if (result.returncode != 0 or "ERROR:" in result.stdout
                    or "SOFTWARE_DISPLAY_DONE" not in result.stdout):
                sys.exit(f"{mode} request failed")
            unavailable = "hardware rendering is unavailable" in result.stdout
            if unavailable != (mode == "hardware"):
                sys.exit(f"Unexpected hardware availability warning for {mode}")


if __name__ == "__main__":
    main()
