#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Test the production saturating incidence transition used by MakeExternals."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "src/exec/libdx/irreggrow.c").read_text()
function = re.search(r"static void\s+CountLineEndpoint\([^)]*\)\s*\{[^}]*\}", source)
assert function
assert source.count("CountLineEndpoint(&visited[*elts++]);") == 2
assert "if (visited[i] == 1)" in source

program = "#include <assert.h>\n" + function.group() + r"""
int main(void)
{
    unsigned char visited[4] = {0};
    CountLineEndpoint(&visited[1]);
    CountLineEndpoint(&visited[2]);
    CountLineEndpoint(&visited[2]);
    const unsigned int boundaries[] = {3, 127, 128, 255, 256, 257, 65536, 65537};
    unsigned int count = 0;
    for (unsigned int i = 0; i < sizeof(boundaries)/sizeof(boundaries[0]); ++i) {
        while (count < boundaries[i]) {
            CountLineEndpoint(&visited[3]);
            ++count;
        }
        assert(visited[0] == 0 && visited[1] == 1);
        assert(visited[2] == 2 && visited[3] == 2);
    }
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "probe.c").write_text(program)
    subprocess.run([*shlex.split(os.environ.get("CC", "cc")), "-std=c99",
                    *shlex.split(os.environ.get("CFLAGS", "-O1 -g")),
                    str(path / "probe.c"), "-o", str(path / "probe")], check=True)
    subprocess.run([str(path / "probe")], check=True)
