#!/usr/bin/env python3
"""Check DXLink command lengths and wire output without a running executive."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DXL = ROOT / "src/uipp/dxl"
CONFIG = """\
#define HAVE_GETPID 1
#define HAVE_UNLINK 1
#define HAVE_STRING_H 1
#define HAVE_UNISTD_H 1
#define HAVE_SYS_SOCKET_H 1
#define HAVE_SYS_SELECT_H 1
#define HAVE_NETINET_IN_H 1
#define HAVE_RAND_MAX 1
#define HAVE_POPEN 1
#define HAVE_PCLOSE 1
#define HAVE_ISATTY 1
#define CXX_HAS_TRUE 1
#define CXX_HAS_FALSE 1
#define SELECT_ARG_TYPE fd_set
"""
PROBE = r"""
#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>
#include "dxlP.h"

DXLError DXLSync(DXLConnection *conn) { return OK; }
DXLError _DXLError(DXLConnection *conn, const char *message) { return ERROR; }
void _dxl_InvalidateSocket(DXLConnection *conn) { conn->fd = -1; }

static void expect_packet(int fd, int id, const char *command)
{
    char expected[2200], actual[2200];
    int length = snprintf(expected, sizeof(expected), "|%d|$lnk|%zu|%s|\n",
                          id, strlen(command), command);
    assert(length > 0 && (size_t)length < sizeof(expected));
    assert(recv(fd, actual, length, MSG_WAITALL) == length);
    assert(memcmp(expected, actual, length) == 0);
}

int main(void)
{
    DXLConnection conn = {0};
    DXLEvent *event;
    int sockets[2];
    char title[1024], file[2048], command[2100], wire[16];
    size_t max_title = 1023 - strlen("open image title=");

    assert(socketpair(AF_UNIX, SOCK_STREAM, 0, sockets) == 0);
    conn.fd = sockets[0];
    conn.dxuiConnected = 1;
    conn.majorVersion = 3;
    conn.id = 42;

    memset(title, 'a', max_title + 1);
    title[max_title] = '\0';
    assert(uiDXLOpenImageByTitle(&conn, title) == OK);
    snprintf(command, sizeof(command), "open image title=%s", title);
    expect_packet(sockets[1], 42, command);

    title[max_title] = 'a';
    title[max_title + 1] = '\0';
    assert(uiDXLOpenImageByTitle(&conn, title) == ERROR);
    assert(conn.id == 43);
    assert(recv(sockets[1], wire, sizeof(wire), MSG_DONTWAIT) == -1);
    assert(errno == EAGAIN || errno == EWOULDBLOCK);

    memset(file, 'p', sizeof(file) - 1);
    file[sizeof(file) - 1] = '\0';
    event = DXLNewEvent(7, PACK_LINK, file);
    assert(event != NULL && event->contentsSize == sizeof(file));
    assert(memcmp(event->contents, file, sizeof(file)) == 0);
    DXLFreeEvent(event);

    assert(uiDXLSaveVisualProgram(&conn, file) == OK);
    snprintf(command, sizeof(command), "save network %s", file);
    expect_packet(sockets[1], 43, command);

    assert(DXLSendImmediate(&conn, "sync") == OK);
    assert(recv(sockets[1], wire, 6, MSG_WAITALL) == 6);
    assert(memcmp(wire, "$sync\n", 6) == 0);
    close(sockets[0]);
    close(sockets[1]);
    return 0;
}
"""

with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    (tmp / "dxconfig.h").write_text(CONFIG)
    (tmp / "probe.c").write_text(PROBE)
    exe = tmp / "probe"
    compiler = shlex.split(os.environ.get("CC", "cc"))
    flags = shlex.split(os.environ.get("CFLAGS", ""))
    subprocess.run(
        [
            *compiler, *flags, "-std=gnu11", "-ffunction-sections",
            "-fdata-sections", "-Wl,--gc-sections", "-I" + str(tmp),
            "-I" + str(ROOT / "include"), "-I" + str(DXL),
            str(tmp / "probe.c"), str(DXL / "send.c"),
            str(DXL / "save.c"), str(DXL / "windows.c"),
            "-o", str(exe),
        ],
        check=True,
    )
    subprocess.run([str(exe)], check=True, timeout=10)
