/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include <dx/dx.h>
#include "sfile.h"

#if defined(HAVE_TIME_H)
#include <time.h>
#endif
 
#if defined(HAVE_SYS_TIME_H)
#include <sys/time.h>
#endif

#if defined(HAVE_SYS_TIMEB_H)
#include <sys/timeb.h>
#endif

#if defined(HAVE_SYS_TYPES_H)
#include <sys/types.h>
#endif                                         

#if defined(HAVE_UNISTD_H)
#include <unistd.h>
#endif

#if defined(HAVE_SYS_SELECT_H)
#include <sys/select.h>
#endif

#if defined(HAVE_SYS_IOCTL_H)
#include <sys/ioctl.h>
#endif

#if defined(HAVE_STRING_H)
#include <string.h>
#endif

#include <errno.h>

struct sfile
{
    enum 
    {
#if defined(HANDLE_SOCKET)
    	SFILE_SOCKET,
#endif
	SFILE_FDESC,
	SFILE_FPTR
    }			type;
#if defined(HANDLE_SOCKET)
    SOCKET 		socket;
#endif
    int			fd;
    char                buffer[BUFSIZ+1];
    char                *nextchar;
    FILE                *file;
    int			count;
    int			isAtty;
};

int
SFILEisatty(SFILE *SF)
{
    struct sfile *sf = (struct sfile *)SF;
    return sf->isAtty;
}

int
SFILEfileno(SFILE *SF)
{
    struct sfile *sf = (struct sfile *)SF;

    if (sf->type == SFILE_FDESC || sf->type == SFILE_FPTR)
	return sf->fd;
#if defined(HANDLE_SOCKET)
    else if (sf->type == SFILE_SOCKET)
	return sf->socket;
#endif
    else
    {
	fprintf(stderr, "unknown SFILE type\n");
	abort();
    }
    return -1;  /*  quiet the compiler  */
}

SFILE *
socketToSFILE(SOCKET sock)
{
#if !defined(HANDLE_SOCKET)
	return fdToSFILE((int)sock);
#else
   struct sfile *sf = DXAllocate(sizeof(struct sfile));
    if (! sf)
    	return NULL;

    sf->socket 	 = sock;
    sf->type     = SFILE_SOCKET;
    sf->nextchar = NULL;
    sf->count    = 0;
    sf->isAtty	 = 0;

    return (SFILE *)sf;
#endif
}

SFILE *
FILEToSFILE(FILE *fptr)
{
    struct sfile *sf = DXAllocate(sizeof(struct sfile));
    if (! sf)
    	return NULL;

    sf->type     = SFILE_FPTR;
    sf->file	 = fptr;
    sf->fd	 = fptr == NULL ? -1 : fileno(fptr);
    sf->nextchar = NULL;
    sf->count    = 0;
    sf->isAtty	 = fptr == NULL ? 0 : isatty(sf->fd);

    return (SFILE *)sf;
}

SFILE *
fdToSFILE(int fd)
{
    struct sfile *sf = DXAllocate(sizeof(struct sfile));
    if (! sf)
    	return NULL;

    sf->type 	 = SFILE_FDESC;
    sf->file	 = NULL;
    sf->fd	 = fd;
    sf->nextchar = NULL;
    sf->count    = 0;
    sf->isAtty	 = isatty(fd);

    return (SFILE *)sf;
}

int
closeSFILE(SFILE *sf)
{
    struct sfile *ssf = (struct sfile *)sf;

#if defined(HANDLE_SOCKET)
    if (ssf->type == SFILE_SOCKET)
    	closesocket(ssf->socket);
    else if (ssf->type == SFILE_FDESC)
        close(ssf->fd);
    else
        fclose(ssf->file);
#else
    if (ssf->type == SFILE_FDESC)
        close(ssf->fd);
    else
        fclose(ssf->file);
#endif

    DXFree((Pointer)ssf);
    return OK;
}

int
readFromSFILE(SFILE *sf, char *buf, int n)
{
    struct sfile *ssf = (struct sfile *)sf;
    int a = 0, b = 0;
    if (ssf->count > 0)
    {
        a = (ssf->count > n) ? n : ssf->count;
	memcpy(buf, ssf->nextchar, a);
	ssf->nextchar += a;
	ssf->count -= a;
	n -= a;
    }
    if (n)
    {
#if defined(HANDLE_SOCKET)
        if (ssf->type == SFILE_SOCKET) {
		fd_set fdset;
		FD_ZERO(&fdset);
		FD_SET(ssf->socket, &fdset);
		/* need to select here to see if send is possible */
		select(0, NULL, NULL, &fdset, NULL); /* Blocking */
	    b = recv(ssf->socket, buf+a, n, 0);
        }
	else
#endif
	b = read(ssf->fd, buf+a, n);
	buf[a+b] = '\0';
    }
    return a+b;
}

extern void ExQuit();

int
writeToSFILE(SFILE *sf, char *buf, int n)
{
    int rtn;
    struct sfile *ssf = (struct sfile *)sf;

#if defined(HANDLE_SOCKET)
    if (ssf->type == SFILE_SOCKET) {
		fd_set fdset;
		FD_ZERO(&fdset);
		FD_SET(ssf->socket, &fdset);
		/* need to select here to see if send is possible */
		select(0, NULL, &fdset, NULL, NULL); /* Blocking */
		rtn = send(ssf->socket, buf, n, 0);
	}
    else
#endif
/*	errno = 0; */
	rtn = write(ssf->fd, buf, n);

    if (rtn < 0) {

#if defined(_DEBUG) && defined(intelnt)
		int err = WSAGetLastError();
		ExQuit();
#endif
/*	fprintf(stderr, "Errorno is: %d\n", errno); */
    }
    return rtn;
}

extern SFILE *_dxd_exSockFD;

/* A successful zero-byte read is EOF, not a transient read error. */
static int
_SFILE_retryable(int error)
{
    return error == EAGAIN
#ifdef EWOULDBLOCK
        || error == EWOULDBLOCK
#endif
        ;
}

#if defined(HANDLE_SOCKET)
static void
_SFILE_socket_error(void)
{
    int error = WSAGetLastError();
    errno = error == WSAEWOULDBLOCK ? EAGAIN :
            error == WSAEINTR ? EINTR : EIO;
}
#endif

/* Poll with a zero timeout or block with a NULL timeout. */
static int
_SFILE_wait(SFILE *sf, struct timeval *timeout)
{
    int fd = SFILEfileno(sf);
    fd_set fds;
    FD_ZERO(&fds);
#if defined(HANDLE_SOCKET)
    if (((struct sfile *)sf)->type == SFILE_SOCKET)
    {
        int result;
        FD_SET(((struct sfile *)sf)->socket, &fds);
        result = select(0, &fds, NULL, NULL, timeout);
        if (result < 0)
            _SFILE_socket_error();
        return result;
    }
#endif
#if defined(DXD_WIN)
    if (((struct sfile *)sf)->type == SFILE_FPTR && fd >= 0 &&
        GetFileType((HANDLE)_get_osfhandle(fd)) == FILE_TYPE_DISK)
    {
        /* Winsock select only accepts sockets. Disk reads can proceed
         * immediately, including the read that reports EOF. */
        return 1;
    }
#endif
    if (fd < 0 || fd >= FD_SETSIZE)
    {
        errno = EBADF;
        return -1;
    }
    FD_SET(fd, &fds);
    return select(fd+1, &fds, NULL, NULL, timeout);
}

static int
_SFILE_load(SFILE *sf)
{
    struct sfile *ssf = (struct sfile *)sf;
    int count;

    if (ssf->count > 0)
        return 1;

#if defined(DDX)
    if (ssf->fd == -1)
    {
        errno = 0;
        return 0;
    }

    if (ssf->type == SFILE_FPTR && ssf->file && feof(ssf->file))
    {
        errno = 0;
        return 1;
    }
#endif

#if defined(HANDLE_SOCKET)
    if (ssf->type == SFILE_SOCKET)
    {
        count = recv(ssf->socket, ssf->buffer, BUFSIZ, 0);
        if (count < 0)
            _SFILE_socket_error();
    }
    else
#endif
        count = read(ssf->fd, ssf->buffer, BUFSIZ);

    ssf->nextchar = ssf->buffer;
    if (count < 0)
    {
        /* Never store a negative byte count or index the buffer with it. */
        ssf->count = 0;
        return -1;
    }

    ssf->count = count;
    ssf->buffer[count] = '\0';
    errno = 0;
    /* EOF must be delivered to the parser just like available input. */
    return 1;
}

int 
SFILECharReady(SFILE *sf)
{
	int i = 1;
	struct sfile *ssf = (struct sfile *)sf;

	if (ssf->count > 0) return 1;

#if defined(DDX)
	if (ssf->fd == -1) return 0;
#endif

#if defined(HANDLE_SOCKET)

	if (ssf->isAtty)
	{
		int semi, nl, j;
		
		//while(ssf->count > 0 && *ssf->nextchar == 10)
		//{
		//	ssf->count --;
		//	ssf->nextchar --;
		//}

		if (ssf->count == 0)
		{
			ssf->nextchar = ssf->buffer;
			ssf->buffer[0] = '\0';
		}

		for (semi = nl = j = 0; j < ssf->count; j++)
		{
			if (ssf->nextchar[j] == ';') 
				semi ++;
			else if (semi && ssf->nextchar[j] == (char)10)
				nl ++;
		}

		i = 0;
		if (semi && nl)
			i = 1;
		else
		{
			while (kbhit())
			{
				int c = getche();
				if (c == 8)
				{
					if (ssf->count > 0) 
					{
						ssf->count --;
						ssf->nextchar[ssf->count] = '\0';
						putch(' ');
						putch(8);
					}
				}
				else 
				{
					if (c == ';')
					{
						semi ++;
					}
					else if (c == '\r')
					{
						i = 1;
						c = 10;
						putch(10);
					}

					ssf->nextchar[ssf->count++] = c;
					ssf->nextchar[ssf->count] = '\0';
				}
			}
		}
	}
	else
#endif
	{
            struct timeval tv = {0, 0};
            int ready = _SFILE_wait(sf, &tv);
            if (ready > 0)
            {
                int loaded = _SFILE_load(sf);
                i = loaded > 0 ||
                    (loaded < 0 && errno != EINTR && !_SFILE_retryable(errno));
            }
            else
                i = ready < 0 && errno != EINTR && !_SFILE_retryable(errno);
	}

	return i;
}

int
SFILEGetChar(SFILE *sf)
{
    struct sfile *ssf = (struct sfile *)sf;

    while (ssf->count == 0)
    {
        int loaded = _SFILE_load(sf);
        if (loaded >= 0)
        {
            if (ssf->count == 0)
                return EOF;
            break;
        }
        if (errno == EINTR)
            continue;
        if (_SFILE_retryable(errno))
        {
            int ready;
            /* The parser needs a complete token; do not return a fake EOF
             * or spin if another executive process made the fd nonblocking. */
            do
                ready = _SFILE_wait(sf, NULL);
            while (ready < 0 && errno == EINTR);
            if (ready >= 0)
                continue;
        }
        {
            int error = errno;
            DXWarning("Cannot read executive input: %s", strerror(error));
            errno = error;
            return EOF;
        }
    }

    ssf->count--;
    return (unsigned char)*ssf->nextchar++;
}

int
SFILEIoctl(SFILE *sf, int cmd, void *argp)
{
    struct sfile *ssf = (struct sfile *)sf;

#if defined(DDX)
    if (ssf->fd < 0)
        return 1;
#endif

#if defined(HANDLE_SOCKET)
    if (ssf->type == SFILE_SOCKET)
	return ioctlsocket(ssf->socket, cmd, argp);
    else
#endif
#if defined(HAVE_SYS_IOCTL_H)
    return ioctl(ssf->fd, cmd, argp);
#else
    return 1;
#endif
}
