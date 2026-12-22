/* Convert the sample regular scalar grid into OpenDX's text format.
 * The input contains counts, origin, deltas, then scalar values.
 * See external.data and programs/ImportExternalFilter.net.
 */
#include <errno.h>
#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int read_count(FILE *in, int *count)
{
    char token[128], *end;
    long value;
    if (fscanf(in, "%127s", token) != 1)
        return 0;
    errno = 0;
    value = strtol(token, &end, 10);
    if (errno || *end || value < 2 || value > INT_MAX)
        return 0;
    *count = (int)value;
    return 1;
}

static int read_value(FILE *in, double *value)
{
    char token[128], *end;
    if (fscanf(in, "%127s", token) != 1)
        return 0;
    errno = 0;
    *value = strtod(token, &end);
    return !errno && !*end && isfinite(*value);
}

static FILE *open_input(const char *name)
{
    FILE *in = fopen(name, "r");
    const char *root;
    char *path;
    size_t size;
    /* The bundled network uses a path relative to the OpenDX root. */
    if (in || strcmp(name, "samples/data/external.data") != 0)
        return in;
    root = getenv("DXEXECROOT");
    if (!root || !*root)
        root = getenv("DXROOT");
    if (!root || !*root)
        return NULL;
    size = strlen(root) + strlen(name) + 2;
    path = malloc(size);
    if (!path)
        return NULL;
    snprintf(path, size, "%s/%s", root, name);
    in = fopen(path, "r");
    free(path);
    return in;
}

int main(int argc, char **argv)
{
    FILE *in;
    int nx, ny, nz, i, items;
    double x, y, z, dx, dy, dz, value;
    int status = EXIT_FAILURE;

    if (argc != 2) {
        fprintf(stderr, "Usage: externalfilter <filename>\n");
        return EXIT_FAILURE;
    }
    in = open_input(argv[1]);
    if (!in) {
        perror(argv[1]);
        return EXIT_FAILURE;
    }
    if (!read_count(in, &nx) || !read_count(in, &ny) || !read_count(in, &nz) ||
        nx > INT_MAX / ny || nx * ny > INT_MAX / nz ||
        !read_value(in, &x) || !read_value(in, &y) || !read_value(in, &z) ||
        !read_value(in, &dx) || !read_value(in, &dy) || !read_value(in, &dz)) {
        fprintf(stderr, "Invalid grid header\n");
        goto done;
    }
    items = nx * ny * nz;
    printf("object 1 class gridpositions counts %d %d %d\n", nx, ny, nz);
    printf("origin %.9g %.9g %.9g\n", x, y, z);
    printf("delta %.9g 0 0\ndelta 0 %.9g 0\ndelta 0 0 %.9g\n", dx, dy, dz);
    printf("object 2 class gridconnections counts %d %d %d\n", nx, ny, nz);
    printf("attribute \"ref\" string \"positions\"\n");
    printf("attribute \"element type\" string \"cubes\"\n");
    printf("object 3 class array type float rank 0 items %d data follows\n", items);
    for (i = 0; i < items; ++i) {
        if (!read_value(in, &value)) {
            fprintf(stderr, "Invalid or missing scalar value\n");
            goto done;
        }
        printf("%.9g\n", value);
    }
    printf("attribute \"dep\" string \"positions\"\n");
    printf("object 4 class field\n");
    printf("component \"positions\" 1\ncomponent \"connections\" 2\ncomponent \"data\" 3\nend\n");
    if (fflush(stdout) == 0 && !ferror(stdout))
        status = EXIT_SUCCESS;
done:
    fclose(in);
    return status;
}
