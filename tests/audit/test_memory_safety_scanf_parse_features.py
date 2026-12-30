#!/usr/bin/env python3
"""Compile the real Parse module against a small scalar-object API double.

This probe exercises m_Parse, parseit and copyformat without starting DX.
The executive feature suite separately checks the real object/runtime API.
"""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HEADER = r"""
#ifndef DX_DX_H
#define DX_DX_H
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int Error;
typedef void *Pointer;
typedef enum { TYPE_BYTE, TYPE_SHORT, TYPE_INT, TYPE_FLOAT, TYPE_DOUBLE,
               TYPE_STRING } Type;
typedef struct DXObject {
    Type type;
    char *text;
    union { int i; short h; float f; double d; } value;
} *Object, *Array;
#define OK 1
#define ERROR 0
#define ERROR_BAD_PARAMETER 1
#define ERROR_DATA_INVALID 2
#define CATEGORY_REAL 0
#define MAX(a,b) ((a)>(b)?(a):(b))
int DXExtractString(Object, char **);
Pointer DXAllocate(size_t);
void DXFree(Pointer);
void DXSetError(int, const char *, ...);
Object DXNewString(const char *);
Array DXNewArray(Type, int, int);
int DXAddArrayData(Array, int, int, Pointer);
void DXDelete(Object);
#endif
"""
PROBE = r"""
#include "dx/dx.h"
#include <assert.h>
#include <math.h>

int m_Parse(Object *in, Object *out);
static int errors;
enum Failure { NONE, ALLOC_FIRST, ALLOC_SECOND, NEW_ARRAY, ADD_ARRAY_DATA, NEW_STRING };
static enum Failure failure;
static int allocation_calls, live_allocations, live_objects;

Pointer DXAllocate(size_t n) {
    ++allocation_calls;
    if ((failure == ALLOC_FIRST && allocation_calls == 1) ||
        (failure == ALLOC_SECOND && allocation_calls == 2)) {
        DXSetError(ERROR_BAD_PARAMETER, "allocation failed");
        return NULL;
    }
    Pointer ptr = malloc(n);
    if (ptr) ++live_allocations;
    return ptr;
}
void DXFree(Pointer p) {
    if (p) { --live_allocations; free(p); }
}
void DXSetError(int code, const char *message, ...) {
    (void)code; (void)message; ++errors;
}
Object DXNewString(const char *text) {
    if (failure == NEW_STRING) {
        DXSetError(ERROR_BAD_PARAMETER, "string allocation failed");
        return NULL;
    }
    Object o = calloc(1, sizeof(*o));
    assert(o);
    ++live_objects;
    o->type = TYPE_STRING;
    o->text = malloc(strlen(text) + 1);
    assert(o->text);
    strcpy(o->text, text);
    return o;
}
int DXExtractString(Object o, char **text) {
    if (!o || o->type != TYPE_STRING) return 0;
    *text = o->text;
    return 1;
}
Array DXNewArray(Type type, int category, int rank) {
    if (failure == NEW_ARRAY) {
        DXSetError(ERROR_BAD_PARAMETER, "array allocation failed");
        return NULL;
    }
    assert(category == CATEGORY_REAL && rank == 0);
    Object o = calloc(1, sizeof(*o));
    assert(o); ++live_objects; o->type = type; return o;
}
int DXAddArrayData(Array a, int start, int count, Pointer data) {
    if (failure == ADD_ARRAY_DATA) {
        DXSetError(ERROR_BAD_PARAMETER, "array data allocation failed");
        return ERROR;
    }
    assert(start == 0 && count == 1);
    switch (a->type) {
        case TYPE_SHORT: memcpy(&a->value.h, data, sizeof(short)); break;
        case TYPE_INT: memcpy(&a->value.i, data, sizeof(int)); break;
        case TYPE_FLOAT: memcpy(&a->value.f, data, sizeof(float)); break;
        case TYPE_DOUBLE: memcpy(&a->value.d, data, sizeof(double)); break;
        default: assert(0);
    }
    return OK;
}
void DXDelete(Object o) {
    if (o) { --live_objects; free(o->text); free(o); }
}

static void parse(const char *text, const char *format, Object *out) {
    Object in[2] = {DXNewString(text), format ? DXNewString(format) : NULL};
    int before = errors;
    assert(m_Parse(in, out) == OK && errors == before);
    DXDelete(in[0]); DXDelete(in[1]);
}
static void clear(Object *out, int used) {
    int i;
    for (i = 0; i < used; ++i) { assert(out[i]); DXDelete(out[i]); }
    for (; i < 21; ++i) assert(out[i] == NULL);
}
static double number(Object o, Type type) {
    assert(o && o->type == type);
    switch (type) {
        case TYPE_SHORT: return o->value.h;
        case TYPE_INT: return o->value.i;
        case TYPE_FLOAT: return o->value.f;
        case TYPE_DOUBLE: return o->value.d;
        default: assert(0); return 0;
    }
}
static void expect_error(Object *in, enum Failure injected) {
    Object out[21];
    int before=errors;
    int old_allocations=live_allocations, old_objects=live_objects;
    allocation_calls=0;
    failure=injected;
    assert(m_Parse(in,out)==ERROR && errors>before);
    failure=NONE;
    clear(out,0);
    assert(live_allocations==old_allocations && live_objects==old_objects);
}
static void bad_record(const char *text,const char *format,enum Failure injected) {
    Object in[2]={DXNewString(text),DXNewString(format)};
    expect_error(in,injected);
    DXDelete(in[0]); DXDelete(in[1]);
}
int main(void) {
    Object out[21];
    struct { const char *text, *format; Type type; double value; } cases[] = {
        {"-42", "%d", TYPE_INT, -42},
        {"+37", "%d", TYPE_INT, 37},
        {"0x2a", "%i", TYPE_INT, 42},
        {"125", "%u", TYPE_INT, 125},
        {"52", "%o", TYPE_INT, 42},
        {"2A", "%x", TYPE_INT, 42},
        {"-125", "%hd", TYPE_SHORT, -125},
        {"123", "%hu", TYPE_SHORT, 123},
        {"023", "%hi", TYPE_SHORT, 19},
        {"-2.5", "%f", TYPE_FLOAT, -2.5},
        {"1.25e2", "%e", TYPE_FLOAT, 125},
        {"0.125", "%lf", TYPE_DOUBLE, 0.125},
        {"-6.25e-1", "%le", TYPE_DOUBLE, -0.625},
        {"3.125", "%lg", TYPE_DOUBLE, 3.125},
        {"count=17", "count=%d", TYPE_INT, 17},
        {"%42", "%%%d", TYPE_INT, 42},
        {"25kg", "%dkg", TYPE_INT, 25},
    };
    for (size_t i=0; i<sizeof(cases)/sizeof(cases[0]); ++i) {
        parse(cases[i].text, cases[i].format, out);
        assert(fabs(number(out[0],cases[i].type)-cases[i].value) < 1e-6);
        clear(out,1);
    }
    struct { const char *text, *format, *expected; } words[] = {
        {"  sample", "%s", "sample"},
        {"sample", "%3s", "sam"},
        {"north,west", "%[^,]", "north"},
        {"123abc", "%[0-9]", "123"},
        {"station west", NULL, "station"},
    };
    for (size_t i=0; i<sizeof(words)/sizeof(words[0]); ++i) {
        parse(words[i].text, words[i].format, out);
        assert(out[0]->type == TYPE_STRING);
        assert(strcmp(out[0]->text, words[i].expected) == 0);
        clear(out,1);
    }
    parse("1,2,3", "%d,%d,%d", out);
    for (int i=0;i<3;++i) assert(number(out[i], TYPE_INT) == i+1);
    clear(out,3);
    parse("4 8 16", "%d %d %d", out);
    assert(number(out[0],TYPE_INT)==4 && number(out[1],TYPE_INT)==8 &&
           number(out[2],TYPE_INT)==16);
    clear(out,3);
    parse("0.25,0.5,0.75", "%lf,%lf,%lf", out);
    for (int i=0;i<3;++i) assert(number(out[i],TYPE_DOUBLE)==0.25*(i+1));
    clear(out,3);
    parse("x=-3;y=5", "x=%d;y=%d", out);
    assert(number(out[0],TYPE_INT)==-3 && number(out[1],TYPE_INT)==5);
    clear(out,2);
    parse("12%25", "%d%%%d", out);
    assert(number(out[0],TYPE_INT)==12 && number(out[1],TYPE_INT)==25);
    clear(out,2);
    parse("north:17", "%[^:]:%d", out);
    assert(strcmp(out[0]->text,"north")==0 && number(out[1],TYPE_INT)==17);
    clear(out,2);

    /* Ordinary incomplete records and injected allocation failures verify
       that no output is returned after a failed operation. */
    bad_record("12:", "%d:%d", NONE);
    bad_record("count=", "count=%d", NONE);
    bad_record("site=12", "count=%d", NONE);
    Object missing[2]={NULL,NULL};
    expect_error(missing,NONE);
    Object wrong_format[2]={DXNewString("12"),DXNewArray(TYPE_INT,CATEGORY_REAL,0)};
    expect_error(wrong_format,NONE);
    DXDelete(wrong_format[0]); DXDelete(wrong_format[1]);
    for (enum Failure mode=ALLOC_FIRST;mode<=ADD_ARRAY_DATA;++mode)
        bad_record("12","%d",mode);
    bad_record("station","%s",NEW_STRING);
    assert(live_allocations==0 && live_objects==0);
    return 0;
}
"""

with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    (tmp / "dx").mkdir()
    (tmp / "dx" / "dx.h").write_text(HEADER)
    (tmp / "dxconfig.h").write_text("#define HAVE_STRING_H 1\n")
    (tmp / "probe.c").write_text(PROBE)
    exe = tmp / "probe"
    cc = shlex.split(os.environ.get("CC", "cc"))
    flags = shlex.split(os.environ.get("CFLAGS", ""))
    subprocess.run(
        [*cc, *flags, "-std=c99", "-I", str(tmp), str(tmp / "probe.c"),
         str(ROOT / "src/exec/dxmods/parse.c"), "-lm", "-o", str(exe)],
        check=True,
    )
    subprocess.run([str(exe)], check=True, timeout=10)
