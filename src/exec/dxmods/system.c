/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/
/*
 * $Header: /src/master/dx/src/exec/dxmods/system.c,v 1.6 2006/01/03 17:02:25 davidt Exp $
 */

#include <dxconfig.h>

#if defined(HAVE_STRING_H)
#include <string.h>
#endif

#include <dx/dx.h>
#include <ctype.h>

#if !defined(DX_DISABLE_SYSTEM_MODULE) && !defined(intelnt) && !defined(WIN32)
#include <errno.h>
#include <fcntl.h>
#include <spawn.h>
#include <sys/wait.h>
#include <unistd.h>
extern char **environ;

/* System accepts a shell program. Pass it unchanged to exactly one shell. */
static int run_system_script(char *cmd)
{
    char *argv[] = { "sh", "-c", "--", cmd, NULL };
    posix_spawn_file_actions_t actions;
    pid_t pid, result;
    int status, err;

    err = posix_spawn_file_actions_init(&actions);
    if (err)
        return err;
    err = posix_spawn_file_actions_addopen(&actions, STDIN_FILENO,
                                           "/dev/null", O_RDONLY, 0);
    if (!err)
        err = posix_spawn(&pid, "/bin/sh", &actions, NULL, argv, environ);
    posix_spawn_file_actions_destroy(&actions);
    if (err)
        return err;
    do {
        result = waitpid(pid, &status, 0);
    } while (result < 0 && errno == EINTR);
    /* Preserve the module's existing treatment of script exit status. */
    return result < 0 ? errno : 0;
}
#endif

int
m_System(Object *in, Object *out)
{
#if defined(DX_DISABLE_SYSTEM_MODULE)
    (void)in;
    (void)out;
    DXSetError(ERROR_NOT_IMPLEMENTED, "System module disabled in this build");
    return ERROR;
#else
    char *cmd;
#if defined(intelnt) || defined(WIN32)
#define MAX_CMD_ARGS 30
    char *p[MAX_CMD_ARGS];
    char *s;
    int i, j;
#endif

    if (DXExtractString(in[0], &cmd)) {
#if defined(intelnt) || defined(WIN32)
        char *buf = (char *)DXAllocate(strlen(cmd) + 1);
        char *buf2 = (char *)DXAllocate(strlen(cmd) + 1);
	int quote = 0;
        if (!buf || !buf2 || !*cmd) {
            DXFree(buf);
            DXFree(buf2);
            if (!*cmd)
                DXSetError(ERROR_BAD_PARAMETER, "empty command");
            return ERROR;
        }
        strcpy(buf, cmd);
	s = buf;
	for (i = 0; *s && (i < MAX_CMD_ARGS - 1); s++, i++) {
        p[i] = s;
	    if(*s == '"') { 
	    	quote = 1; 
	    	s++;
	    }
	    p[i+1] = NULL;
		if (quote == 1) {
			for ( ; *s && *s != '"'; s++);
			quote = 0;
		}
		else
		for ( ; *s && isspace((unsigned char)*s) && *s != '"'; s++);
	    for ( ; *s && !isspace((unsigned char)*s); s++);
	    if (*s)
		*s = '\0';
	      else
	        break;
	}		
	for (s = *p; s && *s; s++)
	    if (*s == '/')
			*s = '\\';

	strcpy(buf2, p[0]);
	s = buf2;
	if(*s == '"') {
	    s++;
	    buf2[strlen(buf2)-1] = '\0';
	}
	
	DXDebug("S", "cmd: %s", s);
	
	for(j = 0; j <= i; j++)
		DXDebug("S", "p[%d]: %s", j, p[j]);

	spawnvp(_P_WAIT, s, p);
        DXFree(buf2);
        DXFree(buf);
#else
        int err = run_system_script(cmd);
        if (err) {
            DXSetError(ERROR_INTERNAL, "System process error %d", err);
            return ERROR;
        }
#endif
    } else
	DXErrorReturn(ERROR_BAD_PARAMETER, "bad command string");

    return OK;
#endif
}
