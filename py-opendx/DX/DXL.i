// SPDX-License-Identifier: MIT
%module _native
%{
#include <dxl.h>
#ifndef DXL_HAS_HANDLER_REMOVAL
#error "Install matching OpenDX headers and shared libraries before building py-opendx"
#endif
extern int DXLLoadMacroFile(DXLConnection *, const char *);

/* DXLink calls these synchronously with the GIL held. Queue events so
 * Python handlers can raise or unregister after DXLink returns. */
static void notify(PyObject *target, PyObject *args) {
    if (!args) return;
    PyObject *result = PyObject_CallObject(target, args);
    Py_DECREF(args);
    Py_XDECREF(result);
}
static void message(DXLConnection *c, const char *msg, void *data) {
    if (!PyErr_Occurred()) notify(data, Py_BuildValue("(s)", msg));
}
static void value(DXLConnection *c, const char *name, const char *v, void *data) {
    if (!PyErr_Occurred()) notify(data, Py_BuildValue("(ss)", name, v));
}
static void broken(DXLConnection *c, void *data) {
    if (!PyErr_Occurred()) notify(data, PyTuple_New(0));
}
%}
%exception {
    $action
    if (PyErr_Occurred()) SWIG_fail;
}
%ignore DXLSetBrokenConnectionCallback;
%ignore DXLSetMessageHandler;
%ignore DXLRemoveMessageHandler;
%ignore DXLSetValueHandler;
%ignore DXLSetErrorHandler;
%ignore DXLGetExecutionStatus;
%ignore DXLQuery;
%ignore exDXLExecuteOnceNamedWithArgs;
%ignore exDXLExecuteOnceNamedWithArgsV;
%ignore exDXLExecuteOnChangeNamedWithArgs;
%ignore exDXLExecuteOnChangeNamedWithArgsV;
%include "dxl.h"
int DXLLoadMacroFile(DXLConnection *, const char *);
%inline %{
static int status(DXLConnection *c) {
    int state = 0;
    return DXLGetExecutionStatus(c, &state) ? state : -1;
}
static int on_message(DXLConnection *c, int packet, const char *match, PyObject *cb) {
    return DXLSetMessageHandler(c, packet, match, message, cb);
}
static int off_message(DXLConnection *c, int packet, const char *match) {
    return DXLRemoveMessageHandler(c, packet, match, message);
}
static int on_value(DXLConnection *c, const char *name, PyObject *cb) {
    return DXLSetValueHandler(c, name, value, cb);
}
static int on_broken(DXLConnection *c, PyObject *cb) {
    DXLSetBrokenConnectionCallback(c, cb == Py_None ? NULL : broken, cb);
    return 1;
}
static PyObject *query(DXLConnection *c, const char *msg, int size) {
    if (size < 1 || size > 1048576) {
        PyErr_SetString(PyExc_ValueError, "invalid query buffer size");
        return NULL;
    }
    char *buf = PyMem_Calloc((size_t)size + 1, 1);
    if (!buf) return PyErr_NoMemory();
    int rc = DXLQuery(c, msg, size, buf);
    PyObject *result = rc < 0 ? Py_NewRef(Py_None) : PyUnicode_FromString(buf);
    PyMem_Free(buf);
    return result;
}
%}
