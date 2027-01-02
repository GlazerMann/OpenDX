"""Compile the POSIX runner and check quoting, stdin and completion."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
s = (root / 'src/exec/dxmods/system.c').read_text()
code = s[s.index('#include <errno.h>'):s.index('#endif', s.index('static int run_system_script'))]
code += """
int main(int argc, char **argv) {
    return run_system_script(argv[1]) ? 1 : 0;
}
"""
with tempfile.TemporaryDirectory() as d:
    exe = Path(d) / 'runner'
    subprocess.run([os.getenv('CC', 'cc'), '-std=gnu99', '-x', 'c', '-', '-o', exe],
                   input=code, text=True, check=True)
    for script, expected in [
        ("""printf '%s' 'literal "$HOME" and spaces'""", 'literal "$HOME" and spaces'),
        ('read line || printf empty', 'empty'),
        ('printf first; printf second', 'firstsecond'),
        ('exit 7', ''),
    ]:
        got = subprocess.check_output([exe, script], input='parent input\n',
                                      text=True, timeout=10)
        assert got == expected, (got, expected)
