#ifndef DX_SECUREIO_H
#define DX_SECUREIO_H

#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>

#if defined(HAVE_UNISTD_H)
#include <unistd.h>
#define DX_SECURE_OPEN open
#define DX_SECURE_FDOPEN fdopen
#define DX_SECURE_CLOSE close
#else
#include <io.h>
#define DX_SECURE_OPEN _open
#define DX_SECURE_FDOPEN _fdopen
#define DX_SECURE_CLOSE _close
#endif

#ifndef O_BINARY
#define O_BINARY 0
#endif

static inline FILE *DXSecureFopen(const char *path, const char *mode)
{
    int flags;
    int fd;
    FILE *stream;

    if (mode[0] == 'w')
	flags = O_CREAT | O_TRUNC;
    else if (mode[0] == 'a')
	flags = O_CREAT | O_APPEND;
    else
	return fopen(path, mode);

    flags |= strchr(mode, '+') ? O_RDWR : O_WRONLY;
    if (strchr(mode, 'b'))
	flags |= O_BINARY;

    fd = DX_SECURE_OPEN(path, flags, 0600);
    if (fd < 0)
	return NULL;

    stream = DX_SECURE_FDOPEN(fd, mode);
    if (!stream) {
	int saved_errno = errno;
	DX_SECURE_CLOSE(fd);
	errno = saved_errno;
    }

    return stream;
}

#endif
