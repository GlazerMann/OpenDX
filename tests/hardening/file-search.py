"""Run the executive file search with a counted allocator and temporary files."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / 'src/exec/dpexec/loader.c').read_text()
code = r"""
#include <assert.h>
#include <limits.h>
#include <string.h>
#include <stdlib.h>
#include <sys/stat.h>
typedef int Error;
typedef void *Pointer;
#define DXDebug(...) ((void)0)
#define DXSetError(...) ((void)0)
#define DX_DIR_SEPARATOR ':'
#define OK 1
#define ERROR 0
static int live, fail;
static size_t capacity;
static void *DXAllocate(unsigned int bytes) {
    if (fail) return NULL;
    capacity = bytes;
    live++;
    return malloc(bytes);
}
static void DXFree(void *p) {
    if (p) live--;
    free(p);
}
""" + source[source.index('static int absoluteName('):] + r"""
static void check(char *name, char *ext, char *expected) {
    char *path = NULL;
    int ok = _dxf_fileSearch(name, &path, ext, "DX_TEST_DIRS");
    assert(ok == (expected != NULL));
    if (expected) {
        assert(path && !strcmp(path, expected));
        assert(capacity == strlen(path) + 1);
        DXFree(path);
    } else assert(!path);
    assert(!live);
}
int main(int argc, char **argv) {
    size_t bytes = 1;
    assert(countPathBytes(&bytes, INT_MAX - 1));
    assert(!countPathBytes(&bytes, 1) && bytes == INT_MAX);
    assert(!countPathBytes(&bytes, (size_t)-1));
    check("direct", NULL, "./direct");
    check(argv[1], NULL, argv[1]);
    check("local", "so", "./local.so");
    check("sample", "so", "./second dir/sample.so");
    check("plain", "so", "./second dir/plain");
    check("missing", "so", NULL);
    check("second dir", NULL, NULL);
    check("", NULL, NULL);
    fail = 1;
    check("direct", NULL, NULL);
    check("sample", "so", NULL);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder / 'second dir').mkdir()
    for name in ['direct', 'local.so', 'second dir/sample.so', 'second dir/plain']:
        (folder / name).touch()
    exe = folder / 'test'
    flags = ['-fsanitize=address,undefined'] if os.getenv('SANITIZE') else []
    subprocess.run([os.getenv('CC', 'cc'), '-std=gnu99', *flags, '-x', 'c',
                    '-', '-o', exe], input=code, text=True, check=True)
    subprocess.run([exe, folder / 'direct'], cwd=folder, check=True,
                   env=dict(os.environ, DX_TEST_DIRS='first:second dir'))
