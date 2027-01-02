#ifndef DX_LIBDX_ALLOCLIMIT_H
#define DX_LIBDX_ALLOCLIMIT_H

#include <errno.h>
#include <limits.h>
#include <stdlib.h>

/* DX allocation requests are unsigned int. Reserve zero for an empty cache. */
#define DX_DEFAULT_BLOCK_LIMIT (512U * 1024U * 1024U)

static unsigned int dx_parse_block_limit(const char *value)
{
    unsigned long limit;
    char *end;
    int saved, invalid;

    if (!value || value[0] < '0' || value[0] > '9')
        return DX_DEFAULT_BLOCK_LIMIT;
    saved = errno;
    errno = 0;
    limit = strtoul(value, &end, 0);
    invalid = errno != 0 || *end != 0;
    errno = saved;
    if (invalid)
        return DX_DEFAULT_BLOCK_LIMIT;
    return limit == 0 || limit >= UINT_MAX ? UINT_MAX : (unsigned int)limit;
}

static unsigned int dx_block_limit(void)
{
#if defined(__GCC_ATOMIC_INT_LOCK_FREE) && __GCC_ATOMIC_INT_LOCK_FREE == 2
    static unsigned int cached;
    unsigned int value = __atomic_load_n(&cached, __ATOMIC_RELAXED);
    if (!value) {
        unsigned int expected = 0;
        value = dx_parse_block_limit(getenv("DX_LOCAL_ALLOC_LIMIT"));
        if (!__atomic_compare_exchange_n(&cached, &expected, value, 0,
                                         __ATOMIC_RELAXED, __ATOMIC_RELAXED))
            value = expected;
    }
    return value;
#else
    /* No shared mutable state on compilers without lock-free builtins. */
    return dx_parse_block_limit(getenv("DX_LOCAL_ALLOC_LIMIT"));
#endif
}

static int dx_block_allowed(unsigned int n)
{
    unsigned int limit = dx_block_limit();
    if (n <= limit)
        return 1;
    DXSetError(ERROR_NO_MEMORY,
               "block of %u bytes exceeds DX_LOCAL_ALLOC_LIMIT (%u bytes)",
               n, limit);
    return 0;
}
#endif
