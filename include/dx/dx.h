/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/


#ifndef _LIBDX_H
#define _LIBDX_H

#include <dxconfig.h>

#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#ifdef HAVE_UNISTD_H
#include <unistd.h>
#endif


#ifdef HAVE_SYS_TYPES_H
#include <sys/types.h>
#endif

#if defined(HAVE_WINDOWS_H) && (defined(intelnt) || defined(WIN32))
#if defined(HAVE_WINSOCK2_H)
#include <winsock2.h>
#else
#include <winsock.h>
#endif
#include <windows.h>
#include <sys/stat.h>
#ifndef S_IRUSR
#define S_IRUSR S_IREAD
#endif
#ifndef S_IWUSR
#define S_IWUSR S_IWRITE
#endif
#ifndef S_IXUSR
#define S_IXUSR S_IEXEC
#endif
#ifndef S_IXGRP
#define S_IXGRP S_IEXEC
#endif
#ifndef S_IXOTH
#define S_IXOTH S_IEXEC
#endif
#define EADDRINUSE      WSAEADDRINUSE
#endif

#if defined(HAVE_CYGWIN_SOCKET_H)
#include <cygwin/socket.h>
#elif defined(HAVE_SYS_SOCKET_H)
#include <sys/socket.h>
#elif defined(HAVE_SOCKET_H)
#include <socket.h>
#endif

#ifdef HAVE_SYS_UN_H
#include <sys/un.h>
#endif

#if defined(HAVE__ERRNO) && !defined(errno)
#define errno _Errno()
#endif

#include <dx/arch.h>

#include <dx/error.h>
#include <dx/timing.h>
#include <dx/memory.h>
#include <dx/object.h>
#include <dx/cache.h>
#include <dx/task.h>
#include <dx/basic.h>

#include <dx/private.h>
#include <dx/array.h>
#include <dx/arrayhandles.h>
#include <dx/string.h>
#include <dx/field.h>
#include <dx/group.h>
#include <dx/helper.h>
#include <dx/extract.h>
#include <dx/component.h>
#include <dx/import.h>

#include <dx/partition.h>
#include <dx/resampling.h>
#include <dx/grow.h>

#include <dx/render.h>
#include <dx/xform.h>
#include <dx/screen.h>
#include <dx/clipped.h>
#include <dx/camera.h>
#include <dx/light.h>
#include <dx/image.h>

#include <dx/advanced.h>
#include <dx/geometry.h>

#include <dx/seglist.h>
#include <dx/hash.h>
#include <dx/invalid.h>

#include <dx/pending.h>
#include <dx/pick.h>
#include <dx/version.h>

#include <dx/UserInteractors.h>

#if INLINE
#include <vector.c>
#include <basic.c>
#endif

static inline FILE *
DXSecureFopen(const char *path, const char *mode)
{
    if (!path || !mode)
	return NULL;

    if (strchr(mode, 'r'))
	return fopen(path, mode);

#if defined(WIN32) || defined(intelnt) || defined(os2)
    int flags = 0;
#else
    int flags = 0;
#endif

    if (strchr(mode, 'w'))
	flags = O_WRONLY | O_CREAT | O_TRUNC;
    else if (strchr(mode, 'a'))
	flags = O_WRONLY | O_CREAT | O_APPEND;

    if (strchr(mode, '+'))
	flags = (flags & ~O_WRONLY) | O_RDWR;

#if defined(WIN32) || defined(intelnt) || defined(os2)
#ifdef O_BINARY
    if (strchr(mode, 'b'))
	flags |= O_BINARY;
#endif
    int fd = _open(path, flags, _S_IREAD | _S_IWRITE);
    if (fd < 0)
	return NULL;
    FILE *fp = _fdopen(fd, mode);
    if (!fp)
	_close(fd);
    return fp;
#else
#ifdef O_BINARY
    if (strchr(mode, 'b'))
	flags |= O_BINARY;
#endif
    int fd = open(path, flags, S_IRUSR | S_IWUSR);
    if (fd < 0)
	return NULL;
    FILE *fp = fdopen(fd, mode);
    if (!fp)
	close(fd);
    return fp;
#endif
}

#ifndef NO_STD_H
#include <stdio.h>
#include <stdlib.h>
#endif

#endif

