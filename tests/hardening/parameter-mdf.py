"""Compile the production string-building code with small UI stand-ins."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/uipp/dxui/ParameterDefinition.C").read_text()
start = source.index('char *ParameterDefinition::getMDFString')
end = source.index('void ParameterDefinition::setDescriptiveValue', start)
code = r"""
#include <string>
#include <cassert>
#include <cstring>
#define ASSERT assert
#define FALSE 0

#define EqualString(a,b) (strcmp(a,b)==0)
#define DuplicateString strdup
typedef int Cacheability;
enum { InputDerivesOutputCacheTag = 1, OutputFullyCached = 2 };
struct ParameterDefinition {
    bool input, view, visible;
    int cache, reroute;
    const char *description;
    ParameterDefinition *getTypes() { return this; }
    int getSize() { return 2; }
    const char *const *getTypeStrings() {
        static const char *names[] = {"scalar", "integer"};
        return names;
    }
    const char *getNameString() { return "data"; }
    const char *getDefaultValue() { return "NULL"; }
    const char *getDescription() { return description; }
    bool isInput() { return input; }
    bool isViewable() { return view; }
    bool getDefaultVisibility() { return visible; }
    int getDefaultCacheability() { return cache; }
    int getRerouteOutput() { return reroute; }
    char *getMDFString();
};
""" + source[start:end] + r"""

int main() {
    ParameterDefinition p = {true, true, true, 1, 0, NULL};
    char *s = p.getMDFString();
    assert(!strcmp(s, "INPUT data  ; scalar or integer ;  ; \n"));
    free(s);
    std::string desc(65536, 'x');
    p.description = desc.c_str();
    p.visible = false;
    p.cache = 3;
    p.reroute = 4;
    s = p.getMDFString();
    assert(s == "INPUT data [visible:0 cache:3 reroute:3 ] ; scalar or integer ;  ; " + desc + "\n");
    free(s);
    p.input = p.view = false;
    p.cache = 2;
    p.description = NULL;
    s = p.getMDFString();
    assert(!strcmp(s, "OUTPUT data [visible:2 ] ; scalar or integer ; \n"));
    free(s);
}
"""
with tempfile.TemporaryDirectory() as folder:
    exe = Path(folder) / "check"
    for flags in [[]]:
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++11", *flags,
                        "-x", "c++", "-", "-o", exe], input=code, text=True, check=True)
        subprocess.run([exe], cwd=folder, check=True)
