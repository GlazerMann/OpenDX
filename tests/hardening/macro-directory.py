"""Compile the production string-building code with small UI stand-ins."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/uipp/dxui/MacroDefinition.C").read_text()
start = source.index('#if defined(HAVE__FINDFIRST)\nstatic std::string macroSearchPattern')
end = source.index("boolean MacroDefinition::LoadMacro(", start)
pattern = source[source.index("static std::string macroSearchPattern", start):
                 source.index("#endif", start)]
code = r"""
#include <string>
#include <cassert>
#include <cstring>
#define ASSERT assert
#define FALSE 0

#include <cstdio>
#include <cstdlib>
#include <cerrno>
#include <dirent.h>
#include <regex.h>
#include <unistd.h>
#define HAVE_OPENDIR 1
#define HAVE_DIRENT_H 1
#define HAVE_REGCOMP 1
#define HAVE_REGEX_H 1
#define TRUE 1
#define MALLOC malloc
typedef int boolean;
static char *DuplicateString(const char *s) {
    return strcpy(new char[strlen(s)+1], s);
}
static void ErrorMessage(const char *, ...) { assert(false); }
static std::string loaded;
struct Network {
    static FILE *OpenNetworkFILE(const char *path, boolean *encoded, char **) {
        *encoded = 0;
        return fopen(path, "r");
    }
    static void CloseNetworkFILE(FILE *f, boolean) { fclose(f); }
};
struct MacroDefinition {
    static boolean LoadMacroDirectories(const char *, boolean, char **, boolean);
    static void LoadMacroFile(FILE *, const char *path, boolean, boolean *, boolean) {
        loaded = path;
    }
};
""" + pattern + source[start:end] + r"""

int main() {
    assert(macroSearchPattern("") == "*.net");
    assert(macroSearchPattern("dir") == "dir/*.net");
    assert(macroSearchPattern("dir/") == "dir/*.net");
    assert(macroSearchPattern("C:") == "C:*.net");
    assert(macroSearchPattern("C:\\") == "C:\\*.net");
    char *message = NULL;
    assert(MacroDefinition::LoadMacroDirectories("macros", 0, &message, 0));
    assert(loaded == "macros/test.net" && !message);
    std::string longName(65536, 'x');
    std::string paths = "missing:" + longName;
    assert(!MacroDefinition::LoadMacroDirectories(paths.c_str(), 0, &message, 0));
    assert(message);
    std::string errors(message);
    assert(errors.find("Failed opening directory missing: ") == 0);
    assert(errors.find("\nFailed opening directory " + longName + ": ") != std::string::npos);
    free(message);
}
"""
with tempfile.TemporaryDirectory() as folder:
    exe = Path(folder) / "check"
    (Path(folder) / "macros").mkdir()
    (Path(folder) / "macros/test.net").touch()
    for flags in [[]]:
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++11", *flags,
                        "-x", "c++", "-", "-o", exe], input=code, text=True, check=True)
        subprocess.run([exe], cwd=folder, check=True)
