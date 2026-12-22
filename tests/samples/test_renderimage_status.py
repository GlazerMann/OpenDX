import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / "dxsamples-4.4.0"


class RenderImageStatusTest(unittest.TestCase):
    def test_success_and_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dx").mkdir()
            (root / "dx/dx.h").write_text("""
#include <stdlib.h>
typedef void *Object;
typedef int ModuleInput;
typedef int ModuleOutput;
#define ERROR 0
static inline void DXInitModules(void) {}
static inline void DXModSetStringInput(ModuleInput *a, const char *b, const char *c) {}
static inline void DXModSetObjectInput(ModuleInput *a, const char *b, Object c) {}
static inline void DXModSetFloatInput(ModuleInput *a, const char *b, float c) {}
static inline void DXModSetObjectOutput(ModuleOutput *a, const char *b, Object *c) {
    *c = NULL;
}
static inline int DXCallModule(const char *a, int b, ModuleInput *c, int d, ModuleOutput *e) {
    return getenv("FAIL_DX_CALL") == NULL;
}
static inline void DXReference(Object a) {}
static inline void DXDelete(Object a) {}
""")
            exe = root / "renderimage"
            subprocess.run(
                [os.environ.get("CC", "cc"), "-std=c11", "-I", str(root),
                 str(SAMPLES / "callmodule/renderimage.c"), "-o", str(exe)],
                check=True,
            )
            subprocess.run([str(exe)], check=True)
            result = subprocess.run([str(exe)], env={**os.environ, "FAIL_DX_CALL": "1"})
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
