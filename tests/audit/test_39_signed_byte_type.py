#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compile production signed-byte statistics and comparators on both byte models."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
configure = (ROOT / "configure.ac").read_text()
alias = re.search(r"AH_VERBATIM\(\[dx_numeric_byte_type\], \[([^]]*)\]\)", configure)
assert alias
source = (ROOT / "src/exec/libdx/stats.c").read_text()


def macro(name):
    lines = source.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("#define " + name + "("))
    end = start
    while lines[end].rstrip().endswith("\\"):
        end += 1
    return "\n".join(lines[start:end + 1])


assert "scalar_stats(dx_byte, -128, 127)" in source
assert "scalar_conv(dx_byte)" in source
assert "dx_byte##ss##_stat" in source and "dx_byte##ss##_conv" in source

prefix = r"""
#include <assert.h>
#include <string.h>
typedef void *ICH;
struct stats { double min,max,sum,sumsq,avg,sigma; int counts,isvalid; };
static int DXIsElementInvalidSequential(ICH h, int i) { (void)h; (void)i; return 0; }
static void add_moment(struct stats *s, double v) {
    ++s->counts;
    s->avg += (v - s->avg) / s->counts;
}
"""
program = r"""
scalar_stats(dx_byte, -128, 127)
scalar_conv(dx_byte)
scalar_stats(ubyte, 0, 255)
scalar_conv(ubyte)
int main(void) {
    const unsigned char raw[] = {128, 255, 0, 1, 127};
    dx_byte data[5];
    float widened[5];
    struct stats s = {0};
    memcpy(data, raw, sizeof(data));
    dx_byteS_stat(data, 5, &s, 0);
    dx_byteS_conv(data, 5, widened);
    assert(s.min == -128 && s.max == 127 && s.sum == -1 && s.counts == 5);
    assert(widened[0] == -128 && widened[1] == -1 && widened[4] == 127);
    ubyte values[5];
    memcpy(values, raw, sizeof(values));
    ubyteS_stat(values, 5, &s, 0);
    ubyteS_conv(values, 5, widened);
    assert(s.min == 0 && s.max == 255 && s.sum == 511);
    assert(widened[0] == 128 && widened[1] == 255);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    for storage in ("signed", "unsigned"):
        legacy = f"typedef {storage} char byte;\ntypedef unsigned char ubyte;\n"
        (path / "probe.c").write_text(legacy + alias.group(1) + prefix +
                                     macro("scalar_stats") + "\n" +
                                     macro("scalar_conv") + "\n" + program)
        subprocess.run([*shlex.split(os.environ.get("CC", "cc")), "-std=c99",
                        *shlex.split(os.environ.get("CFLAGS", "-O1 -g")),
                        str(path / "probe.c"), "-o", str(path / "probe")], check=True)
        subprocess.run([str(path / "probe")], check=True)
    (path / "probe.cpp").write_text("typedef unsigned char byte;\n" + alias.group(1) +
        "\n#include <cstddef>\n#include <type_traits>\n"
        "static_assert(std::is_signed<dx_byte>::value, \"signed data type required\");\n"
        "static_assert(std::is_unsigned<byte>::value, \"native byte must be unchanged\");\n"
        "int main() { std::byte value{}; (void)value; }\n")
    subprocess.run([*shlex.split(os.environ.get("CXX", "c++")), "-std=c++17",
                    str(path / "probe.cpp"), "-o", str(path / "probe-cxx")], check=True)

# Autoconf can define missing platform types as preprocessor macros rather than
# typedefs. Compile the actual comparator declarations on both configurations:
# forwarding a type macro into a token-pasting macro can change the symbol name.
comparators = (ROOT / "src/exec/dxmods/_cat_util.c").read_text()
start = comparators.index("#define CMP_NAMED(")
end = comparators.index("#undef CMP_NAMED", start) + len("#undef CMP_NAMED")
comparator_block = comparators[start:end]
comparator_probe = r"""
#include <assert.h>
typedef void *Pointer;
typedef struct { int count; } catinfo;
""" + comparator_block + r"""
int main(void) {
    catinfo cp = {2};
    dx_byte a[] = {0, -128}, b[] = {0, 127};
    ubyte u[] = {0, 128}, v[] = {0, 127};
    ushort h[] = {0, 65535}, i[] = {0, 1};
    uint j[] = {0, 1}, k[] = {0, 2};
    assert(_dxf_cat_cmp_char(&cp, a, b) == -1);
    assert(_dxf_cat_cmp_char(&cp, b, a) == 1);
    assert(_dxf_cat_cmp_char(&cp, a, a) == 0);
    assert(_dxf_cat_cmp_ubyte(&cp, u, v) == 1);
    assert(_dxf_cat_cmp_ushort(&cp, h, i) == 1);
    assert(_dxf_cat_cmp_uint(&cp, j, k) == -1);
    cp.count = 1;
    assert(_dxf_cat_cmp_char(&cp, a, b) == 0);
    assert(_dxf_cat_cmp_ubyte(&cp, u, v) == 0);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    for use_macros in (False, True):
        types = {"ubyte": "unsigned char", "ushort": "unsigned short",
                 "uint": "unsigned int"}
        legacy = "".join(
            f"#define {name} {ctype}\n" if use_macros else f"typedef {ctype} {name};\n"
            for name, ctype in types.items()
        )
        (path / "probe.c").write_text(legacy + alias.group(1) + comparator_probe)
        subprocess.run([*shlex.split(os.environ.get("CC", "cc")), "-std=c99",
                        *shlex.split(os.environ.get("CFLAGS", "-O1 -g")),
                        str(path / "probe.c"), "-o", str(path / "probe")], check=True)
        subprocess.run([str(path / "probe")], check=True)
