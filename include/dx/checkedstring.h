/* SPDX-License-Identifier: MIT */
#ifndef DX_CHECKEDSTRING_H
#define DX_CHECKEDSTRING_H

#include <stddef.h>
#include <string.h>

/* Return false without modifying the destination when the result will
 * not fit. Capacity includes the terminating NUL. */
static inline int dx_string_append(char *dst, size_t capacity, const char *src)
{
    char *end;
    size_t length;
    if (!dst || !src || !capacity)
        return 0;
    end = (char *)memchr(dst, '\0', capacity);
    if (!end)
        return 0;
    length = strlen(src);
    if (length >= capacity - (size_t)(end - dst))
        return 0;
    memmove(end, src, length + 1);
    return 1;
}

static inline int dx_string_copy(char *dst, size_t capacity, const char *src)
{
    size_t length;
    if (!dst || !src || !capacity)
        return 0;
    length = strlen(src);
    if (length >= capacity)
        return 0;
    memmove(dst, src, length + 1);
    return 1;
}

/* For display-only diagnostics, retain as much of the text as fits.
 * Never use this for names, paths, expressions or command arguments. */
static inline void dx_message_append(char *dst, size_t capacity, const char *src)
{
    char *end;
    size_t available, length;
    if (!dst || !src || !capacity)
        return;
    end = (char *)memchr(dst, '\0', capacity);
    if (!end) {
        dst[capacity - 1] = '\0';
        return;
    }
    available = capacity - (size_t)(end - dst) - 1;
    for (length = 0; length < available && src[length]; ++length)
        ;
    memmove(end, src, length);
    end[length] = '\0';
}
#endif
