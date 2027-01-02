"""Exercise the General Array string-slot, field-width and size checks."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2] / "src/exec/dxmods"
io = (root / "genimp_io.c").read_text()
parse = (root / "genimp_parse.c").read_text()
imp = (root / "genimp.c").read_text()


def function(source, name):
    match = re.search(
        rf"^static\s+(?:Error|int)\s+{name}\([^;]*?\)\s*\{{.*?^\}}",
        source, re.M | re.S,
    )
    assert match, f"Missing production helper: {name}"
    return match[0]


code = r'''
#include <assert.h>
#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int Error;
typedef signed char dx_byte;
typedef unsigned char ubyte;
typedef enum {
    TYPE_BYTE, TYPE_UBYTE, TYPE_SHORT, TYPE_USHORT, TYPE_INT,
    TYPE_UINT, TYPE_FLOAT, TYPE_DOUBLE, TYPE_STRING
} Type;
#define OK 1
#define MAX_DSTR 256
#define DXReAllocate realloc
#define ERROR 0
#define ERROR_DATA_INVALID 1
#define ERROR_MISSING_DATA 2
#define ERROR_INTERNAL 3
#define DXD_MIN_BYTE SCHAR_MIN
#define DXD_MAX_BYTE SCHAR_MAX
#define DXD_MAX_UBYTE UCHAR_MAX
#define DXD_MIN_SHORT SHRT_MIN
#define DXD_MAX_SHORT SHRT_MAX
#define DXD_MAX_USHORT USHRT_MAX
#define DREF(TYPE, PTR, INDEX) (((TYPE *)(PTR))[INDEX])
#define DXErrorGoto(code, ...) do { DXSetError(code, __VA_ARGS__); goto error; } while (0)
static int reported;
static void DXSetError(int code, const char *message, ...)
{
    (void)code;
    (void)message;
    ++reported;
}
''' + "\n".join(
    [function(io, name) for name in (
        "copy_fixed_field", "advance_fixed_offset", "copy_ascii_string",
        "binary_length", "doread", "skip_bdata",
        "skip_ascii", "_dxf_getline", "read_ascii_string", "store_ascii_number",
        "read_ascii", "convert_string",
    )] + [
        function(parse, "parse_general_count"),
        function(imp, "general_field_fits"),
    ]
) + r'''

static FILE *stream(const char *text)
{
    FILE *fp = tmpfile();
    assert(fp);
    assert(fputs(text, fp) >= 0);
    rewind(fp);
    return fp;
}

int main(void)
{
    char slots[10] = {0, 0, 0, 0, 'G', 0, 0, 0, 0, 'G'};
    char field[5];
    char max_count[64];
    char fixed[] = "a b\n";
    char too_long[] = "abcde";
    char empty[] = "";
    int nl = 0;
    int number = 0;
    size_t offset = 2;
    FILE *fp;

    {
        int bytes = 0;
        char buf[5] = {0, 0, 0, 0, 'G'};
        assert(binary_length(2, 2, 1, &bytes) && bytes == 4);
        assert(!binary_length(INT_MAX, 1, 1, &bytes) && bytes == 4);
        assert(!binary_length(INT_MAX, 2, 4, &bytes));
        assert(!binary_length(1, 0, 4, &bytes));
        fp = stream("abcd12");
        assert(!doread(buf, 4, 5, fp));
        assert(doread(buf, 4, 4, fp) && !memcmp(buf, "abcd", 4));
        assert(buf[4] == 'G');
        assert(!skip_bdata(fp, -1));
        assert(skip_bdata(fp, 2));
        assert(!skip_bdata(fp, 1));
        fclose(fp);
        fp = stream("abc");
        assert(!doread(buf, 4, 4, fp) && buf[4] == 'G');
        fclose(fp);
    }

    fp = stream(" a b\nc");
    assert(skip_ascii(fp, 0) && getc(fp) == ' ');
    assert(skip_ascii(fp, 2) && getc(fp) == '\n');
    assert(skip_ascii(fp, 1));
    assert(!skip_ascii(fp, 1));
    fclose(fp);
    fp = stream("one ");
    assert(!skip_ascii(fp, 2));
    fclose(fp);
    {
        char *line = malloc(MAX_DSTR);
        int i;
        assert(line);
        fp = tmpfile();
        assert(fp);
        for (i = 0; i < MAX_DSTR - 2; ++i)
            fputc('x', fp);
        fputs("\nnext\n", fp);
        for (i = 0; i < MAX_DSTR * 2; ++i)
            fputc('y', fp);
        rewind(fp);
        assert(_dxf_getline(&line, fp) && strlen(line) == MAX_DSTR - 1);
        assert(_dxf_getline(&line, fp) && !strcmp(line, "next\n"));
        assert(_dxf_getline(&line, fp) && strlen(line) == 2 * MAX_DSTR);
        assert(!_dxf_getline(&line, fp));
        fclose(fp);
        fp = tmpfile();
        assert(fp);
        fputc(0, fp);
        rewind(fp);
        assert(!_dxf_getline(&line, fp));
        fclose(fp);
        free(line);
    }

    /* The fixed-width reader preserves internal spaces and ends each slot. */
    assert(convert_string(fixed, TYPE_STRING, slots, 0, &nl, 4));
    assert(!nl && strcmp(slots, "a b") == 0 && slots[4] == 'G');
    assert(convert_string(fixed, TYPE_STRING, slots, 5, &nl, 4));
    assert(strcmp(slots + 5, "a b") == 0 && slots[9] == 'G');
    reported = 0;
    assert(!convert_string(too_long, TYPE_STRING, slots, 0, &nl, 4));
    assert(!convert_string(empty, TYPE_STRING, slots, 0, &nl, 4));
    assert(reported == 2 && slots[4] == 'G' && slots[9] == 'G');

    /* Free-format input keeps the next word and supports EOF after a word. */
    fp = stream(" abc def");
    assert(read_ascii(fp, TYPE_STRING, slots, 0, 4));
    assert(strcmp(slots, "abc") == 0 && slots[4] == 'G');
    assert(getc(fp) == ' ');
    assert(read_ascii(fp, TYPE_STRING, slots, 5, 4));
    assert(strcmp(slots + 5, "def") == 0 && slots[9] == 'G');
    assert(!read_ascii(fp, TYPE_STRING, slots, 0, 4));
    fclose(fp);

    fp = stream("abcde");
    reported = 0;
    assert(!read_ascii(fp, TYPE_STRING, slots, 0, 4));
    assert(reported == 1 && slots[4] == 'G' && slots[9] == 'G');
    fclose(fp);

    fp = stream("12");
    assert(read_ascii(fp, TYPE_INT, &number, 0, 0) && number == 12);
    fclose(fp);

    {
        unsigned int u = 0;
        float f = 1.0f;
        char text[64];
        snprintf(text, sizeof(text), "%u", UINT_MAX);
        assert(store_ascii_number(text, TYPE_UINT, &u, 0) && u == UINT_MAX);
        assert(!store_ascii_number("-1", TYPE_UINT, &u, 0) && u == UINT_MAX);
        assert(!store_ascii_number("1e9999", TYPE_FLOAT, &f, 0) && f == 1.0f);
        assert(store_ascii_number(" -2.5 ", TYPE_FLOAT, &f, 0) && f == -2.5f);
        assert(!store_ascii_number("12x", TYPE_INT, &number, 0));
        assert(number == 12);
        fp = stream("23x");
        assert(!read_ascii(fp, TYPE_INT, &number, 0) && number == 12);
        fclose(fp);
    }

    assert(copy_fixed_field(field, sizeof(field), "abcd", 0, 4));
    assert(strcmp(field, "abcd") == 0);
    assert(copy_fixed_field(field, sizeof(field), "ab", 1, 4));
    assert(strcmp(field, "b") == 0);
    assert(!copy_fixed_field(field, sizeof(field), "abc", 0, 5));
    assert(!copy_fixed_field(field, sizeof(field), "abc", 4, 1));
    assert(!copy_fixed_field(field, sizeof(field), "abc", 0, 0));
    assert(advance_fixed_offset(&offset, 3, 4) && offset == 14);
    offset = (size_t)-1;
    assert(!advance_fixed_offset(&offset, 1, 1));
    assert(offset == (size_t)-1);

    assert(parse_general_count("12", INT_MAX, 0) == 12);
    assert(parse_general_count("12]", INT_MAX - 1, 1) == 12);
    assert(parse_general_count("-1", INT_MAX, 0) == -1);
    assert(parse_general_count("12x", INT_MAX, 0) == -1);
    snprintf(max_count, sizeof(max_count), "%d", INT_MAX);
    assert(parse_general_count(max_count, INT_MAX, 0) == INT_MAX);
    assert(parse_general_count(max_count, INT_MAX - 1, 1) == -1);

    assert(general_field_fits(3, 4, 1));
    assert(general_field_fits(INT_MAX, 1, 1));
    assert(!general_field_fits(INT_MAX, 2, 1));
    assert(!general_field_fits(INT_MAX, 1, 2));
    assert(!general_field_fits(1, 0, 1));
    assert(!general_field_fits(-1, 1, 1));
    return 0;
}
'''

with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "general-array-strings"
    subprocess.run([*shlex.split(os.getenv("CC", "cc")),
                    *shlex.split(os.getenv("CFLAGS", "")),
                    "-std=c99", "-x", "c", "-", "-o", str(exe)],
                   input=code, text=True, check=True)
    subprocess.run([str(exe)], check=True)
