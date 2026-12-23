# SPDX-License-Identifier: MIT
import os
import runpy
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

import pytest


@pytest.fixture
def server(monkeypatch):
    root = Path(__file__).resolve().parents[1] / "DX"
    dx = ModuleType("DX")
    dx.__path__ = [str(root)]
    dx.DXEXEC = "custom-dx"
    api = ModuleType("DX.DXL")
    api.DXError = RuntimeError
    for name in ("StartDX", "ExitDX", "SetErrorHandler", "SetBrokenConnectionCallback",
                 "Send", "SetString", "SetValueHandler"):
        setattr(api, "DXL" + name, Mock())
    monkeypatch.setitem(sys.modules, "DX", dx)
    monkeypatch.setitem(sys.modules, "DX.DXL", api)
    code = runpy.run_path(str(root / "DXServer.py"), run_name="DX.DXServer")
    return code["DXServer"](), api


def test_reopen(server, monkeypatch):
    dx, api = server
    monkeypatch.setenv("DXROOT", "/keep")
    before = dict(os.environ)
    for _ in range(2):
        with dx:
            with pytest.raises(RuntimeError):
                dx.Open()
        dx.Close()
        assert dx.conn is None
    assert api.DXLExitDX.call_count == 2
    api.DXLStartDX.assert_called_with("custom-dx -execonly", None)
    assert dict(os.environ) == before


def test_setup_failure(server):
    dx, api = server
    api.DXLSetErrorHandler.side_effect = ValueError
    with pytest.raises(ValueError):
        dx.Open()
    api.DXLExitDX.assert_called_once()
    assert dx.conn is None
