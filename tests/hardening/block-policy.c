#include <assert.h>
#include <pthread.h>
#include <stdio.h>
#define DXSetError(...) ((void)0)
#include "../../src/exec/libdx/alloclimit.h"

static void *check_limit(void *arg)
{
    int i;
    for (i = 0; i < 1000; ++i) {
        assert(dx_block_allowed(64));
        assert(!dx_block_allowed(65));
    }
    return arg;
}

int main(void)
{
    pthread_t workers[8];
    int i;
    const char *invalid[] = { NULL, "", "-1", "abc", "0xyz", "64MB", " 0",
                              "9999999999999999999999999999999999999999" };
    errno = EDOM;
    for (i = 0; i < 8; ++i)
        assert(dx_parse_block_limit(invalid[i]) == 536870912U);
    assert(errno == EDOM);
    assert(dx_parse_block_limit("0") == UINT_MAX);
    assert(dx_parse_block_limit("0x40") == 64);
    assert(dx_parse_block_limit("0100") == 64);
    assert(dx_parse_block_limit("64") == 64);
    for (i = 0; i < 8; ++i)
        assert(pthread_create(&workers[i], NULL, check_limit, NULL) == 0);
    for (i = 0; i < 8; ++i)
        assert(pthread_join(workers[i], NULL) == 0);
    return 0;
}
