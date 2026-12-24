# SPDX-License-Identifier: MIT
"""Drive the installed extension through DXLink's real packet parser."""
import os
import select
import socket

import pytest

from DX import DXL as api


def packet(kind, payload):
    data = payload.encode()
    return b"|1|$%s|%d|%s|\n" % (kind.encode(), len(data), data)


@pytest.fixture
def link():
    # Use a separate process since DXLink holds the GIL during its handshake.
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(5)
        pid = os.fork()
        if pid == 0:
            try:
                with listener.accept()[0] as peer:
                    peer.settimeout(5)
                    stream = peer.makefile("rb")
                    stream.readline()
                    peer.sendall(packet("inf", "Executive version: 4 7 0"))
                    for data in stream:
                        if b"trigger" in data:
                            peer.sendall(packet("lnk", "LINK:  DXLOutput VALUE result 42")
                                         + packet("mes", "hello"))
                os._exit(0)
            except BaseException:
                import traceback
                traceback.print_exc()
                os._exit(1)
        try:
            conn = api.DXLConnectToRunningServer(listener.getsockname()[1], "127.0.0.1")
            try:
                yield conn
            finally:
                api.DXLCloseConnection(conn)
        finally:
            assert os.waitpid(pid, 0)[1] == 0


def send(conn):
    api.DXLSend(conn, "trigger;")
    assert select.select([api.DXLGetSocket(conn)], [], [], 3)[0]
    api.DXLHandlePendingMessages(conn)


def test_handlers(link):
    events = []
    api.DXLSetValueHandler(link, "result", lambda *_: pytest.fail("replaced"))
    api.DXLSetValueHandler(link, "result", lambda c, n, v: events.append((c, n, v)))
    api.DXLSetMessageHandler(link, api.PACK_MESSAGE, None, lambda c, m: events.append(m))
    send(link)
    assert events == [(link, "result", "42"), "hello"]
    api.DXLRemoveValueHandler(link, "result")
    api.DXLRemoveMessageHandler(link, api.PACK_MESSAGE, None)
    send(link)
    assert len(events) == 2


def test_callback_exception(link):
    def fail(*args):
        raise LookupError("callback")
    api.DXLSetValueHandler(link, "result", fail)
    with pytest.raises(LookupError, match="callback"):
        send(link)


def test_invalid_connection():
    with pytest.raises(api.DXError):
        api.DXLConnectToRunningServer(0)


def test_close(link):
    api.DXLCloseConnection(link)
    with pytest.raises(api.DXError):
        api.DXLGetSocket(link)


def test_broken(link):
    seen = []
    api.DXLSetErrorHandler(link, lambda *_: None)
    api.DXLSetBrokenConnectionCallback(link, seen.append)
    with socket.fromfd(api.DXLGetSocket(link), socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.shutdown(socket.SHUT_RDWR)
    api.DXLHandlePendingMessages(link)
    assert seen == [link]
    with pytest.raises(api.DXError):
        api.WaitForDXIdle(link)


def test_mixed_handlers(link):
    events = []
    api.DXLSetMessageHandler(link, api.PACK_MESSAGE, "hello", lambda *_: events.append(1))
    api.DXLSetMessageHandler(link, api.PACK_MESSAGE, None, lambda *_: events.append(2))
    api.DXLRemoveMessageHandler(link, api.PACK_MESSAGE, "hello")
    send(link)
    assert events == [2]


def test_timeout_and_types(link):
    api.DXLSetInteger(link, "n", 7)
    api.DXLSetScalar(link, "x", 3.5)
    api.DXLSetString(link, "title", "Δ")
    with pytest.raises(TypeError):
        api.DXLSetInteger(link, "n", "bad")
    with pytest.raises(ValueError):
        api.DXLSend(link, "a\0b")
    api.DXLExecuteOnce(link)
    with pytest.raises(TimeoutError):
        api.WaitForDXIdle(link, timeout=0)


def test_callback_lifetime(link):
    import gc
    import weakref
    from unittest.mock import Mock

    callback = Mock()
    ref = weakref.ref(callback)
    api.DXLSetValueHandler(link, "result", callback)
    del callback
    gc.collect()
    send(link)
    ref().assert_called_once_with(link, "result", "42")
    api.DXLRemoveValueHandler(link, "result")
    gc.collect()
    assert ref() is None


def test_value_collision(link):
    # DXLink hashes the first twelve characters, modulo 32.
    seen = []
    api.DXLSetValueHandler(link, "result", lambda *args: seen.append(args))
    api.DXLSetValueHandler(link, "Result", lambda *_: pytest.fail("wrong name"))
    api.DXLRemoveValueHandler(link, "result")
    send(link)
    assert seen == []
    api.DXLRemoveValueHandler(link, "Result")
