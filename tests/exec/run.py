#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run DX scripts through an installed dxexec and compare what they report.

Usage: run.py /path/to/staged/dx [--update] [name ...]

Each NAME.net is fed to the executive in script mode.  Its ECHO, ERROR and
WARNING lines, plus the header line of each printed object, must match
NAME.expected exactly.  Use --update to rewrite the expected files, then
review the diff before committing it.
"""
import difflib
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

REPORTED = re.compile(r'^ *\d+: +(?:ECHO|ERROR|WARNING):|^Field\.|Group\.|^Null Object')


def normalize(line):
    # Graph node numbers and message alignment are not part of the behaviour.
    line = re.sub(r'^ *\d+: +', '', line)
    line = re.sub(r'\b\d+::/', '/', line)
    # Round-off noise around zero differs between compilers and CPUs.
    line = re.sub(r'-?\d+(?:\.\d+)?e-(?:0[6-9]|[1-9]\d)', '0', line)
    return line.rstrip()


def run(executive, env, script):
    with tempfile.TemporaryDirectory() as work:
        for pattern in ('*.csv', '*.dat', '*.general'):
            for fixture in HERE.glob(pattern):
                shutil.copy(fixture, work)
        with open(script, 'rb') as source:
            done = subprocess.run(
                [str(executive), '-p', '1', '-M', '256'], stdin=source,
                cwd=work, env=env, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, timeout=300, check=False)
    output = done.stdout.decode('latin-1')
    lines = [normalize(x) for x in output.splitlines() if REPORTED.search(x)]
    return done.returncode, lines, output


def main(argv):
    update = '--update' in argv
    args = [a for a in argv if a != '--update']
    if not args:
        sys.exit(__doc__)
    root = Path(args[0]).resolve()
    arch = 'bin_linux'
    if platform.system() == 'Darwin':
        arch = 'bin_macos'
    executive = root / arch / 'dxexec'
    if not os.access(executive, os.X_OK):
        sys.exit(f'Missing executable: {executive}')
    env = dict(os.environ, DXROOT=str(root), DXEXECROOT=str(root))
    env.pop('DXDATA', None)

    names = args[1:] or sorted(p.stem for p in HERE.glob('*.net'))
    failed = []
    for name in names:
        status, lines, output = run(executive, env, HERE / f'{name}.net')
        expected_file = HERE / f'{name}.expected'
        if status != 0:
            print(f'FAIL {name}: executive exited with status {status}')
            print(output[-4000:])
            failed.append(name)
            continue
        if update:
            expected_file.write_text(''.join(x + '\n' for x in lines))
            print(f'WROTE {expected_file.name}')
            continue
        expected = expected_file.read_text().splitlines()
        if lines == expected:
            print(f'PASS {name}')
            continue
        print(f'FAIL {name}')
        print('\n'.join(difflib.unified_diff(
            expected, lines, expected_file.name, 'actual', lineterm='')))
        failed.append(name)
    if failed:
        sys.exit('Failed: ' + ', '.join(failed))


if __name__ == '__main__':
    main(sys.argv[1:])
