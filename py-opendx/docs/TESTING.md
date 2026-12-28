# Test groups

From the checkout root, install the wheel with pytest and pytest-cov.
Run `python3 -m pytest py-opendx/tests`. The server tests can run with pytest
alone. Native tests use a local packet peer and the installed DXLink library.
The package must be built against the matching version of the core.

Set `DX_TEST_EXECUTIVE=1` for live calculations, script loading, value relay
and concurrent executives. Set `DX_TEST_GUI=1` under Xvfb with Tk for the
embedded display smoke test. Use an external timeout for both. Run on a
machine where DX can start local child processes. Interactive examples and
benchmarks remain manual. See the original docs/README for the demo list.
