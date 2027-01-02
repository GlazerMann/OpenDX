"""Compile and exercise the corresponding Network.C implementation."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/uipp/dxuilib/Network.C").read_text()
start = source.index('static char *makeNetworkPrefix')
end = source.index('//\n// Get the prefix', start)
code = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
typedef void (*PacketIFCallback)(void *, char *);
""" + source[start:end] + r"""
int main() {
    for (size_t n : {0u, 1u, 1024u, 65536u}) {
        std::string symbol(n, 'a');
        char *prefix = makeNetworkPrefix(symbol.c_str());
        assert(prefix == symbol + "_");
        delete[] prefix;
    }
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "check"
    subprocess.run([os.getenv("CXX", "c++"), "-std=c++11", "-x", "c++",
                    "-", "-o", exe], input=code, text=True, check=True)
    subprocess.run([exe], check=True)
