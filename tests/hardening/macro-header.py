"""Compile and exercise the corresponding Network.C implementation."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/uipp/dxuilib/Network.C").read_text()
start = source.index('static bool emitMacroLine')
end = source.index('boolean Network::printHeader', start)
code = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
typedef void (*PacketIFCallback)(void *, char *);
""" + source[start:end] + r"""
static void capture(void *data, char *text) {
    *static_cast<std::string *>(data) = text;
}
int main() {
    std::string name(65536, 'x'), copy;
    const char *names[] = {"scalar", name.c_str(), NULL};
    assert(macroTypes(NULL).empty());
    assert(macroTypes(names) == "scalar or " + name);
    FILE *file = tmpfile();
    assert(file);
    assert(emitMacroLine(file, capture, &copy, macroTypes(names)));
    assert(copy == "scalar or " + name + "\n");
    rewind(file);
    for (char c : copy)
        assert(fgetc(file) == c);
    assert(fgetc(file) == EOF);
    fclose(file);
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "check"
    subprocess.run([os.getenv("CXX", "c++"), "-std=c++11", "-x", "c++",
                    "-", "-o", exe], input=code, text=True, check=True)
    subprocess.run([exe], check=True)
