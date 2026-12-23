# SPDX-License-Identifier: MIT
"""DXLink API. Keep native callback targets alive until removal or close."""
from collections import deque
from functools import partial
from select import select
from time import monotonic

from . import _native as _c


class DXError(RuntimeError):
    pass


class _Connection:
    def __init__(self, ptr):
        if ptr is None:
            raise DXError("DXLink connection failed")
        self.ptr = ptr
        self.handlers = {}
        self.events = deque()

    def call(self, function, *args):
        if self.ptr is None:
            raise DXError("Connection is closed")
        if function not in (_c.on_message, _c.off_message, _c.on_broken):
            if any(arg is None for arg in args):
                raise TypeError("A required DXLink argument is None")
        if any(isinstance(arg, str) and "\0" in arg for arg in args):
            raise ValueError("Embedded NUL in DXLink text")
        result = function(self.ptr, *args)
        while self.events:
            callback, values = self.events.popleft()
            callback(self, *values)
        return result

    def register(self, key, callback, function, *args):
        if not callable(callback):
            raise TypeError("Expected a callable")
        events = self.events

        def enqueue(*values):
            events.append((callback, values))

        _check(function, self, *args, enqueue)
        self.handlers[key] = enqueue


def _check(function, conn, *args):
    if not conn.call(function, *args):
        raise DXError(f"{function.__name__} failed")


def DXLStartDX(command, host=None):
    if not isinstance(command, str) or not command.strip() or "\0" in command:
        raise ValueError("Expected a DX command")
    return _Connection(_c.DXLStartDX(command, host))


def DXLConnectToRunningServer(port, host=None):
    return _Connection(_c.DXLConnectToRunningServer(port, host))


def _close(conn, function):
    if conn.ptr is None:
        return
    ptr, conn.ptr = conn.ptr, None
    try:
        if function is _c.DXLExitDX and _c.DXLGetSocket(ptr) <= 0:
            function = _c.DXLCloseConnection
        result = function(ptr)
        if result == 0:
            raise DXError(f"{function.__name__} failed")
    finally:
        conn.handlers.clear()
        conn.events.clear()


DXLExitDX = partial(_close, function=_c.DXLExitDX)
DXLCloseConnection = partial(_close, function=_c.DXLCloseConnection)
uiDXLDisconnect = partial(_close, function=_c.uiDXLDisconnect)


def DXLSetValueHandler(conn, name, callback):
    if not isinstance(name, str) or not name or "\0" in name:
        raise ValueError("Invalid value name")
    if not callable(callback):
        raise TypeError("Expected a callable")
    if ("value", name) in conn.handlers:
        DXLRemoveValueHandler(conn, name)
    conn.register(("value", name), callback, _c.on_value, name)


def DXLRemoveValueHandler(conn, name):
    _check(_c.DXLRemoveValueHandler, conn, name)
    conn.handlers.pop(("value", name), None)


def DXLSetBrokenConnectionCallback(conn, callback):
    if callback is None:
        _check(_c.on_broken, conn, None)
        conn.handlers.pop("broken", None)
    else:
        conn.register("broken", callback, _c.on_broken)


def _message_key(packet, match):
    if not isinstance(packet, int) or not 0 <= packet <= DXL_PACKETTYPE_LAST:
        raise ValueError("Invalid packet type")
    if match is not None and not isinstance(match, str):
        raise TypeError("Expected text or None")
    return ("message", packet, match)


def DXLSetMessageHandler(conn, packet, match, callback):
    key = _message_key(packet, match)
    conn.register(key, callback, _c.on_message, packet, match)


def DXLSetErrorHandler(conn, callback):
    DXLSetMessageHandler(conn, _c.PACK_ERROR, None, callback)


def DXLRemoveMessageHandler(conn, packet, match):
    key = _message_key(packet, match)
    if key in conn.handlers:
        _check(_c.off_message, conn, packet, match)
        del conn.handlers[key]


def DXLGetExecutionStatus(conn):
    state = conn.call(_c.status)
    if state < 0:
        raise DXError("Cannot get execution status")
    return state


def DXLQuery(conn, message, length=4096):
    answer = conn.call(_c.query, message, length)
    if answer is None:
        raise DXError("Query failed")
    return answer


def WaitForDXIdle(conn, timeout=60):
    deadline = monotonic() + timeout
    while True:
        if conn.call(_c.DXLIsMessagePending):
            _check(_c.DXLHandlePendingMessages, conn)
        fd = conn.call(_c.DXLGetSocket)
        if fd < 0:
            raise DXError("DX connection broken")
        if not DXLGetExecutionStatus(conn):
            return
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("DX execution did not finish")
        if not conn.call(_c.DXLIsMessagePending):
            select([fd], [], [], remaining)


DXL_PACKETTYPE_LAST = _c.PACK_LINK
DXL_OK, DXL_ERROR = _c.OK, _c.ERROR


def _bind(function):
    if function in (_c.DXLGetSocket, _c.DXLIsMessagePending,
                    _c.DXLSetSynchronization, _c.DXLSetMessageDebugging):
        return lambda conn, *args: conn.call(function, *args)
    return partial(_check, function)


for _name in dir(_c):
    if _name.startswith(("PACK_", "Seq")):
        globals()[_name] = getattr(_c, _name)
    elif _name.startswith(("DXL", "exDXL", "uiDXL")) and _name not in globals():
        globals()[_name] = _bind(getattr(_c, _name))

__all__ = [name for name in globals() if name.startswith(
    ("DXL", "exDXL", "uiDXL", "PACK_", "Seq", "DXError", "WaitForDXIdle"))]
