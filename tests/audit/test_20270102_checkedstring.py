"""Check checked string construction's capacity and termination contract."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
code = r'''
#include <assert.h>
#include <string.h>
#include <dx/checkedstring.h>
int main(void) {
    char text[8] = "ab";
    assert(dx_string_append(text, sizeof text, "cdefg"));
    assert(strcmp(text, "abcdefg") == 0);
    assert(!dx_string_append(text, sizeof text, "h"));
    assert(strcmp(text, "abcdefg") == 0);
    assert(dx_string_copy(text, sizeof text, "a"));
    assert(dx_string_append(text, sizeof text, text));
    assert(strcmp(text, "aa") == 0);
    assert(!dx_string_copy(text, sizeof text, "abcdefgh"));
    assert(strcmp(text, "aa") == 0);
    dx_message_append(text, sizeof text, "123456789");
    assert(strcmp(text, "aa12345") == 0);
    assert(!dx_string_append(text, 0, ""));
    return 0;
}
'''
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "probe"
    subprocess.run([*shlex.split(os.getenv("CC", "cc")),
                    *shlex.split(os.getenv("CFLAGS", "")),
                    "-std=c99", "-I" + str(root / "include"),
                    "-x", "c", "-", "-o", str(exe)],
                   input=code, text=True, check=True)
    subprocess.run([str(exe)], check=True)
