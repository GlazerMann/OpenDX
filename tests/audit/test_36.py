#!/usr/bin/env python3
"""Exercise script EOF and transient input against the real lexer and SFILE."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src/exec/dpexec"
CONFIG = """#define linux 1
#define HAVE_STRING_H 1
#define HAVE_SYS_TYPES_H 1
#define HAVE_SYS_TIME_H 1
#define HAVE_SYS_SELECT_H 1
#define HAVE_UNISTD_H 1
#define HAVE_MALLOC_H 1
#define HAVE_ERRNO_H 1
#define HAS_M_PI 1
#define HAS_M_SQRT2 1
#include <stdint.h>
typedef unsigned char ubyte;
typedef signed char byte;
typedef signed char dx_byte;
typedef uint32_t uint32;
typedef uint16_t uint16;
typedef int32_t int32;
typedef int16_t int16;
"""

# Stub unrelated executive services; compile the real sfile.c and lex.c.
PROBE = r"""
#include <dxconfig.h>
#include <dx/dx.h>
#include <assert.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <unistd.h>
#include "config.h"
#include "yuiif.h"
#include "lex.h"

int _dxd_exIsatty, _dxd_exRshInput, _dxd_exParseError;
Context *_dxd_exContext;
static char command[2048];
static int warnings;
static volatile sig_atomic_t interrupted;

Pointer DXAllocate(unsigned int n) { return malloc(n); }
Pointer DXAllocateLocal(unsigned int n) { return malloc(n); }
Error DXFree(Pointer p) { free(p); return OK; }
void DXWarning(char *message, ...) { warnings++; }
void DXUIMessage(char *who, char *message, ...) {}
char *_dxf_ExStrSave(char *p) { return strdup(p); }
char *_dxf_ExPromptGet(char *p) { return NULL; }
Error _dxf_ExExecCommandStr(char *p)
{
    assert(strlen(p) < sizeof(command));
    strcpy(command, p);
    return OK;
}
extern void _dxf_ExCleanupLex(void);
extern int yylineno, yycharno;

static SFILE *script(const char *text)
{
    FILE *fp = tmpfile();
    assert(fp);
    assert(fwrite(text, 1, strlen(text), fp) == strlen(text));
    assert(fflush(fp) == 0);
    rewind(fp);
    return FILEToSFILE(fp);
}

static void begin(const char *text)
{
    yyin = script(text);
    assert(yyin);
    assert(_dxf_ExInitLex() == OK);
    _dxf_ExLexInit();
    yylineno = 1;
    yycharno = 0;
    command[0] = '\0';
}

static void end(void)
{
    _dxf_ExCleanupLex();
    closeSFILE(yyin);
}

static int token(void)
{
    YYSTYPE value;
    int result = yylex(&value);
    if (result == T_STRING || result == T_ID)
        free(value.s);
    return result;
}

static void expect(const char *text, int first)
{
    begin(text);
    assert(SFILECharReady(yyin));
    errno = EAGAIN; /* Deliberately leave an unrelated error at EOF. */
    assert(token() == first);
    if (first != T_EOF)
        assert(token() == T_EOF);
    end();
}

static void alarm_handler(int signo) { interrupted = 1; }

static void delayed_pipe(int nonblocking)
{
    int fds[2], status;
    pid_t child;
    struct sigaction sa;
    struct itimerval timer = {{0, 0}, {0, 30000}};
    SFILE *sf;

    assert(pipe(fds) == 0);
    if (nonblocking)
        assert(fcntl(fds[0], F_SETFL, O_NONBLOCK) == 0);
    sf = fdToSFILE(fds[0]);
    assert(sf && !SFILECharReady(sf));

    child = fork();
    assert(child >= 0);
    if (child == 0)
    {
        close(fds[0]);
        usleep(150000);
        if (write(fds[1], "A", 1) != 1)
            _exit(2);
        close(fds[1]);
        _exit(0);
    }
    close(fds[1]);

    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = alarm_handler;
    sigemptyset(&sa.sa_mask);
    assert(sigaction(SIGALRM, &sa, NULL) == 0);
    interrupted = 0;
    assert(setitimer(ITIMER_REAL, &timer, NULL) == 0);
    /* Retry both an interrupted read and a nonblocking read. */
    assert(SFILEGetChar(sf) == 'A');
    assert(interrupted);
    assert(SFILEGetChar(sf) == EOF);
    assert(errno == 0);
    assert(waitpid(child, &status, 0) == child);
    assert(WIFEXITED(status) && WEXITSTATUS(status) == 0);
    closeSFILE(sf);
}

int main(void)
{
    SFILE *sf;
    int fds[2];
    char long_command[5001];

    expect("", T_EOF);
    expect("# trailing comment", T_EOF);
    expect("// trailing comment", T_EOF);
    expect("# DOS EOF\032", T_EOF);
    expect("\"unterminated", LEX_ERROR);
    expect("\"escaped\\", LEX_ERROR);
    expect("\"valid\"", T_STRING);
    expect("quit", K_QUIT);
    expect("42", T_INT);

    begin("quit; # trailing comment");
    assert(token() == K_QUIT);
    assert(token() == T_SEMI);
    assert(token() == T_EOF);
    end();

    begin("$quit");
    assert(token() == T_EOF);
    assert(strcmp(command, "quit") == 0);
    end();

    memset(long_command, 'x', sizeof(long_command)-1);
    long_command[0] = '$';
    long_command[sizeof(long_command)-1] = '\0';
    begin(long_command);
    assert(token() == LEX_ERROR);
    assert(command[0] == '\0');
    _dxf_ExLexError(); /* The diagnostic must also fit a long source line. */
    assert(token() == T_EOF);
    end();

    /* EOF after bytes already buffered by the readiness check. */
    sf = script("\377A");
    assert(SFILECharReady(sf));
    assert(SFILEGetChar(sf) == 255);
    assert(SFILEGetChar(sf) == 'A');
    assert(SFILECharReady(sf));
    errno = EAGAIN;
    assert(SFILEGetChar(sf) == EOF);
    assert(errno == 0);
    closeSFILE(sf);

    /* A permanent read error must not corrupt the input buffer. */
    assert(pipe(fds) == 0);
    sf = fdToSFILE(fds[0]);
    close(fds[0]);
    close(fds[1]);
    warnings = 0;
    assert(SFILECharReady(sf));
    assert(SFILEGetChar(sf) == EOF);
    assert(errno == EBADF && warnings == 1);
    closeSFILE(sf);

    delayed_pipe(0);
    delayed_pipe(1);
    return 0;
}
"""

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "dxconfig.h").write_text(CONFIG)
    (path / "probe.c").write_text(PROBE)
    executable = path / "probe"
    subprocess.run(
        shlex.split(os.environ.get("CC", "cc"))
        + shlex.split(os.environ.get("CFLAGS", "-O1 -g"))
        + ["-std=gnu11", "-I", tmp, "-I", str(ROOT / "include"), "-I", str(SRC),
           str(path / "probe.c"), str(SRC / "lex.c"), str(SRC / "sfile.c"),
           "-o", str(executable)],
        check=True,
    )
    subprocess.run([str(executable)], check=True, timeout=10)
