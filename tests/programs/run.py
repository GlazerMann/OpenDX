#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run the dxsamples networks through an installed OpenDX.

Usage: xvfb-run -a -s "-screen 0 1280x1024x24 -noreset" \
           python3 run.py /path/to/staged/dx [exec|ui|builder]

exec     every dxsamples/programs network through dxexec; no ERROR lines
ui       every dxsamples network loaded and executed by dxui; clean exit
builder  the Module Builder starts and stays up

These are smoke tests: they do not compare pictures or values.  An X display
is required.  Run them under xvfb-run, never on a desktop you are using.
Without -noreset the X server resets between programs and refuses some.
"""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[2] / 'dxsamples'

# Programs that report an error today, with the text that must still appear.
# Remove an entry once the sample or the executive is fixed.
KNOWN_ERRORS = {
    'ImportExternalFilter.net': 'error starting external filter',
    'SalesOnStates.net': 'input must be an array',
    'Verify.net': "`connections' component",
}


def check_exec(root, env):
    failed = []
    programs = sorted((SAMPLES / 'programs').glob('*.net'))
    for net in programs:
        with tempfile.TemporaryDirectory() as work, open(net, 'rb') as source:
            try:
                done = subprocess.run(
                    [str(root / 'bin_linux/dxexec'), '-p', '1', '-M', '512'],
                    stdin=source, cwd=work, env=env, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=120, check=False)
            except subprocess.TimeoutExpired:
                failed.append(f'{net.name}: timed out')
                continue
        output = done.stdout.decode('latin-1')
        errors = [x for x in output.splitlines() if 'ERROR:' in x]
        known = KNOWN_ERRORS.get(net.name)
        if done.returncode != 0:
            failed.append(f'{net.name}: exit {done.returncode}\n{output[-2000:]}')
        elif known and not any(known in x for x in errors):
            failed.append(f'{net.name}: expected error "{known}" did not occur')
        elif errors and not known:
            failed.append(f'{net.name}: {errors[0]}')
    return len(programs), failed


def check_ui(root, env):
    failed = []
    networks = sorted(SAMPLES.rglob('*.net'))
    for index, net in enumerate(networks):
        # Alternate between the program editor and the image window.
        mode = '-image' if index % 3 == 1 else '-edit'
        command = [str(root / 'bin_linux/dxui'), '-program', str(net), mode,
                   '-execute', '-processors', '1', '-exitAfter']
        with tempfile.TemporaryDirectory() as work:
            try:
                done = subprocess.run(
                    command, cwd=work, env=env, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=60, check=False)
            except subprocess.TimeoutExpired:
                failed.append(f'{net.relative_to(SAMPLES)}: timed out')
                continue
        if done.returncode != 0:
            output = done.stdout.decode('latin-1')
            failed.append(f'{net.relative_to(SAMPLES)}: exit '
                          f'{done.returncode}\n{output[-2000:]}')
    return len(networks), failed


def check_builder(root, env):
    with tempfile.TemporaryDirectory() as work:
        process = subprocess.Popen(
            [str(root / 'bin_linux/builder')], cwd=work, env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(5)
        status = process.poll()
        if status is None:
            # Closing the window from outside needs a window manager; the
            # builder exits when xvfb-run shuts the X server down.
            return 1, []
    return 1, [f'builder exited early with status {status}']


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if not os.environ.get('DISPLAY'):
        sys.exit('No DISPLAY; run under xvfb-run.')
    root = Path(argv[0]).resolve()
    env = dict(os.environ, DXROOT=str(root), DXEXECROOT=str(root),
               DXDATA=str(SAMPLES / 'data'), DXMACROS=str(SAMPLES / 'macros'),
               DXINCLUDE=str(SAMPLES / 'macros'))
    checks = {'exec': check_exec, 'ui': check_ui, 'builder': check_builder}
    total = []
    for name in argv[1:] or checks:
        count, failed = checks[name](root, env)
        print(f'{name}: {count - len(failed)}/{count} passed', flush=True)
        for failure in failed:
            print(f'FAIL {name} {failure}')
        total += failed
    if total:
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1:])
