#!/usr/bin/env python3
# Compile the actual affected translation units with a minimal Linux config.
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CONFIG = """#define linux 1
#define HAVE_STRING_H 1
#define HAVE_SYS_TYPES_H 1
#define HAVE_SYS_TIME_H 1
#define HAVE_UNISTD_H 1
#define HAVE_MALLOC_H 1
#define HAVE_ERRNO_H 1
#define HAS_M_PI 1
#define HAS_M_SQRT2 1
#include <stdint.h>
typedef unsigned char ubyte;
typedef signed char byte;
typedef signed char dx_byte;
typedef uint32_t uint32;
typedef uint16_t uint16;
typedef int32_t int32;
typedef int16_t int16;
"""

with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "dxconfig.h").write_text(CONFIG)
    for name in ['src/exec/dpexec/exobject.c', 'src/exec/dpexec/graph.c', 'src/exec/dpexec/dpparse.c']:
        subprocess.run(
            shlex.split(os.environ.get("CC", "cc"))
            + ["-std=gnu11", "-fsyntax-only", '-Werror=incompatible-pointer-types',
               "-Werror=pointer-to-int-cast", "-I", tmp, "-I", str(ROOT / "include"), str(ROOT / name)],
            check=True,
        )
