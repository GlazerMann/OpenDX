"""Exercise the production module resolver without loading executable code."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
s = (root / 'src/exec/dpexec/loader.c').read_text()
start = s.rindex('static Error findfile(')
code = """
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/stat.h>
typedef int Error;
#define DXAllocate malloc
#define DXSetError(...) ((void)0)
#define ERROR 0
#define OK 1
""" + s[start:s.index('\n}', start)+2] + """
int main(int argc, char **argv) {
    char *path = argv[1];
    if (!findfile(argv[1], &path, "DXMODULES"))
        return path == NULL ? 1 : 2;
    puts(path);
    free(path);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as d:
    exe = Path(d) / 'check'
    folder = Path(d) / 'module folder'
    folder.mkdir(mode=0o700)
    obj = folder / 'test.so'
    obj.touch(mode=0o600)
    (folder / 'link.so').symlink_to(obj)
    subprocess.run([os.getenv('CC', 'cc'), '-std=gnu99', '-x', 'c', '-',
                    f'-DDX_TRUSTED_MODULE_DIR="{folder}"', '-o', exe],
                   input=code, text=True, check=True)

    def check(name, allowed=False):
        result = subprocess.run([exe, name], text=True, capture_output=True,
                                env=dict(os.environ, DXMODULES=d))
        assert result.returncode == (0 if allowed else 1), name
        assert result.stdout == (str(obj) + '\n' if allowed else '')

    check(obj.name, True)
    for name in ['', '.', '..', 'missing.so', str(obj), './test.so', 'link.so']:
        check(name)
    obj.chmod(0o620)
    check(obj.name)
    obj.chmod(0o600)
    folder.chmod(0o707)
    check(obj.name)
