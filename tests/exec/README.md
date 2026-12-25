# Executive script tests

Each `NAME.net` script is run through an installed `dxexec` in script mode. No
display is needed. The messages it prints must match `NAME.expected`.

    python3 tests/exec/run.py /path/to/staged/dx            # run everything
    python3 tests/exec/run.py /path/to/staged/dx io lists   # run some
    python3 tests/exec/run.py /path/to/staged/dx --update   # rewrite expectations

The expected files record what the executive does today. Read the diff after
`--update`: a changed number or a new `ERROR:` line may be a regression.

The script language has no nested calls, so assign a result before `Echo`.
