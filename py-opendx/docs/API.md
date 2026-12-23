# Working with DXLink

Use `from DX.DXServer import DXServer` for a context manager or call
`Open()` and `Close()` explicitly. Configure the command, module paths and
render mode before opening. `DXEXEC` defaults to `dx` at import time.

The low-level API in `DX.DXL` uses an opaque connection. Use
`DXLStartDX("dx -execonly", None)` for a new executive or
`DXLConnectToRunningServer(port, host)` for an existing one. End a private
executive with `DXLExitDX(conn)`. Detach from an existing server with
`DXLCloseConnection(conn)`. Close in a finally block. Use one thread per
connection and serialize calls. Native calls can block.

`DXLSend` accepts DX script text. `DXLExecuteOnce` executes main.
`WaitForDXIdle(conn, timeout=60)` pumps pending messages until idle and
raises TimeoutError if the polling deadline expires. A native blocking call
can outlast this deadline. Use an external process timeout in batch jobs.

Value callbacks receive (connection, name, value), messages and errors receive
(connection, text), and broken connection callbacks receive (connection).
DXServer value callbacks receive the server as the first argument. Handlers
run after native dispatch returns. Exceptions propagate to the caller.
Use DXLRemoveValueHandler or DXLRemoveMessageHandler to unsubscribe.

DXError indicates a failed operation. DXLQuery returns text for UI queries.
The server class query method and variable-argument execution helpers remain
unsupported. Use trusted DX scripts and commands, including for environment
overrides. The bindings cover DXLink only.
