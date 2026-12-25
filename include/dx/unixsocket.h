#ifndef DX_UNIXSOCKET_H
#define DX_UNIXSOCKET_H

#if defined(HAVE_SYS_UN_H)

#include <errno.h>
#include <stdio.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

static inline int DXUnixSocketDirectory(char *path, size_t size)
{
    int length = snprintf(path, size, "/tmp/.DX-unix-%lu",
			  (unsigned long)geteuid());
    if (length < 0 || (size_t)length >= size) {
	errno = ENAMETOOLONG;
	return -1;
    }

    return 0;
}

static inline int DXEnsureUnixSocketDirectory(void)
{
    char path[64];
    struct stat status;

    if (DXUnixSocketDirectory(path, sizeof(path)) < 0)
	return -1;

    if (mkdir(path, 0700) < 0 && errno != EEXIST)
	return -1;

    if (lstat(path, &status) < 0)
	return -1;
    if (!S_ISDIR(status.st_mode) || status.st_uid != geteuid()) {
	errno = EACCES;
	return -1;
    }

    return chmod(path, 0700);
}

static inline int DXBuildUnixSocketPath(char *path, size_t size, int port)
{
    char directory[64];
    int length;

    if (DXUnixSocketDirectory(directory, sizeof(directory)) < 0)
	return -1;

    length = snprintf(path, size, "%s/DX%d", directory, port);
    if (length < 0 || (size_t)length >= size) {
	errno = ENAMETOOLONG;
	return -1;
    }

    return 0;
}

#endif

#endif
