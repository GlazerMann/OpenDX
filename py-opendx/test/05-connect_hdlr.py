#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Simulate loss of this client's socket without signalling other processes."""
import socket

import DX
from DX import DXL

if __name__ == "__main__":
    conn = DXL.DXLStartDX(DX.DXEXEC + " -execonly", None)
    broken = []
    try:
        DXL.DXLSetBrokenConnectionCallback(conn, broken.append)
        DXL.DXLSetErrorHandler(conn, lambda *_: None)
        with socket.fromfd(DXL.DXLGetSocket(conn), socket.AF_UNIX, socket.SOCK_STREAM) as peer:
            peer.shutdown(socket.SHUT_RDWR)
        try:
            DXL.DXLHandlePendingMessages(conn)
        except DXL.DXError:
            pass
        assert broken == [conn]
    finally:
        DXL.DXLCloseConnection(conn)
