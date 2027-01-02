"""Compile the production string-building code with small UI stand-ins."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/uipp/dxui/Node.C").read_text()
start = source.index('char *Node::inputParameterNamesString')
end = source.index('//\n// Get the name of the input', start)
code = r"""
#include <string>
#include <cassert>
#include <cstring>
#define ASSERT assert
#define FALSE 0

struct Node;
struct Ark {
    Node *source;
    Node *getSourceNode(int &index) { index = 12; return source; }
};
struct Parameter {
    Ark *link;
    bool isConnected() { return link != NULL; }
    Ark *getArk(int) { return link; }
};
struct Node {
    struct Inputs { int n; int getSize() { return n; } } inputParameters;
    int instanceNumber;
    std::string name;
    Parameter inputs[2];
    Node *network;
    bool isMacro() { return true; }
    const char *getInputValueString(int) { return "42"; }
    const char *getNameString() { return name.c_str(); }
    int getInstanceNumber() { return instanceNumber; }
    Parameter *getInputParameter(int i) { return &inputs[i-1]; }
    char *inputParameterNamesString(const char *, const char *);
};
""" + source[start:end] + r"""

int main() {
    Node n = {}, other = {};
    n.network = &n;
    n.name = "Read";
    n.instanceNumber = 4;
    assert(!n.inputParameterNamesString("", NULL));
    n.inputParameters.n = 1;
    char *text = n.inputParameterNamesString("p_", NULL);
#ifdef STATIC_MACROS
    std::string first = "42";
#else
    std::string first = "p_Read_4_in_1";
#endif
    assert(text == first);
    delete[] text;
    other.name.assign(65536, 'x');
    other.instanceNumber = 27;
    Ark link = {&other};
    n.inputs[1].link = &link;
    n.inputParameters.n = 2;
    text = n.inputParameterNamesString("p_", "  ");
    assert(text == "  " + first + ",\n  p_" + other.name + "_27_out_12");
    delete[] text;
}
"""
with tempfile.TemporaryDirectory() as folder:
    exe = Path(folder) / "check"
    for flags in [[], ['-DSTATIC_MACROS']]:
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++11", *flags,
                        "-x", "c++", "-", "-o", exe], input=code, text=True, check=True)
        subprocess.run([exe], cwd=folder, check=True)
