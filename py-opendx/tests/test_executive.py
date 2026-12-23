# SPDX-License-Identifier: MIT
"""Run with an installed shared OpenDX and its launcher on PATH."""
import os
from pathlib import Path

import pytest

from DX import DXL
from DX.DXServer import DXServer


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DXLINK_TIMEOUT", "15")


live = pytest.mark.skipif(os.getenv("DX_TEST_EXECUTIVE") != "1",
                          reason="requires an installed executive")


@live
@pytest.mark.parametrize("from_file", [False, True])
def test_calculation(from_file, tmp_path):
    result = []
    with DXServer() as dx:
        dx.SetValueHandler("result", lambda server, name, value: result.append(int(value)))
        lines = ['answer = Compute("$0 + $1", 19, 23);', 'DXLOutput("result", answer);']
        if from_file:
            path = tmp_path / "compute.net"
            path.write_text("macro main() {\n" + "\n".join(lines) + "\n}\n")
            dx.LoadScript(str(path))
        else:
            dx.BeginMacroDefinition("macro main()")
            for line in lines:
                dx.Send(line)
            dx.EndMacroDefinition()
        dx.ExecuteOnce()
        dx.WaitForIdle()
        assert dx.GetExecutionStatus() == 0
        assert result == [42]
        dx.RemoveValueHandler("result")
    assert dx.conn is None


@live
def test_two_executives():
    with DXServer() as left, DXServer() as right:
        assert left.GetSocket() != right.GetSocket()
        for server in (left, right):
            server.Sync()
            assert server.GetExecutionStatus() == 0


@live
def test_value_relay():
    values = []
    with DXServer() as dx:
        dx.SetValueHandler("result", lambda _, name, v: values.append(int(v)))
        dx.BeginMacroDefinition("macro main()")
        dx.Send('DXLOutput("result", somevalue);')
        dx.EndMacroDefinition()
        for number in (1, 2, 3):
            dx.Send(f"somevalue = {number};")
            dx.ExecuteOnce()
            dx.WaitForIdle()
            assert values[-1] == number


@pytest.mark.skipif(os.getenv("DX_TEST_GUI") != "1", reason="requires Tk and X11")
def test_embedded_display(tmp_path):
    import tkinter as tk

    original = Path(__file__).resolve().parents[1] / "test" / "DisplayTest.net"
    root = tk.Tk()
    try:
        root.geometry("640x480")
        root.update()
        where = f"X{root.winfo_depth()},,#X{root.winfo_id()}"
        network = tmp_path / "embedded.net"
        source = original.read_text()
        assert '"X24,,"' in source
        network.write_text(source.replace('"X24,,"', f'"{where}"'))
        with DXServer() as dx:
            dx.LoadScript(str(network))
            dx.Sync()
            DXL.DXLHandlePendingMessages(dx.conn)
            root.update()
            assert root.winfo_viewable()
    finally:
        root.destroy()
