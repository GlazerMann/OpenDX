/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>

/* real entry point, calls DXmain() immediately */
extern int DXmain(int argc, char **argv, char **envp);

#if defined(intelnt) || defined(WIN32)
#include <dx/dx.h>
#include <shellapi.h>
#include <stdlib.h>
#endif

#if defined(DX_NATIVE_WINDOWS)
extern int DXInitializeWindows(HINSTANCE);
int errno;
#endif

#if defined(HAVE_STDLIB_H)
#include <stdlib.h>
#endif

#if defined(HAVE_UNISTD_H)
#include <unistd.h>
#endif

#if defined(HAVE_SYS_TYPES_H)
#include <sys/types.h>
#endif

void sig(int s)
{
    fprintf(stderr, "%d: signal %d caught\n", getpid(), s);
    abort();
}


#if defined(DX_NATIVE_WINDOWS) && defined(_WINDOWS)

static char * WideToAnsi(LPCWSTR wstr) {
    int len = WideCharToMultiByte(CP_ACP, WC_NO_BEST_FIT_CHARS,
        wstr, -1, NULL, 0, NULL, NULL);
    char *result;
    if (len <= 0)
        return NULL;
    result = (char *)malloc(len);
    if (!result)
        return NULL;
    if (!WideCharToMultiByte(CP_ACP, WC_NO_BEST_FIT_CHARS,
                            wstr, -1, result, len, NULL, NULL)) {
        free(result);
        return NULL;
    }
    return result;
}

char **argv = NULL;
char **envp = NULL;
int argc = 0;
int 
WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance,
			LPSTR lpCmdLine, int nShowCmd)

#else

int 
main (argc, argv, envp)
    int		argc;
    char	**argv;
    char	**envp;
#endif

{
#if defined(DX_NATIVE_WINDOWS) && defined(_WINDOWS)
	LPWSTR *wargv; int i;
#endif
#if defined(intelnt) || defined(WIN32)
    {
		WSADATA wsadata;
		int i;

		i = WSAStartup(MAKEWORD(1,1),&wsadata);
		if (i!=0) {
			fprintf(stderr, "Unable to initialize executive networking (%d).\n", i);
			exit (1);
		}
    }
#endif

#if defined(DX_NATIVE_WINDOWS) && defined(_WINDOWS)
	wargv = CommandLineToArgvW( GetCommandLineW(), &argc );
    if (!wargv || argc < 0)
        return 1;
    argv = (char **)calloc((size_t)argc + 1, sizeof(*argv));
    if (!argv) {
        LocalFree(wargv);
        return 1;
    }
    for (i = 0; i < argc; ++i) {
        argv[i] = WideToAnsi(wargv[i]);
        if (!argv[i]) {
            while (i > 0)
                free(argv[--i]);
            free(argv);
            LocalFree(wargv);
            return 1;
        }
    }
    LocalFree(wargv);
	if (!DXInitializeWindows(hInstance)) {
			MessageBox(NULL, TEXT("Could not initialize windows. Now exiting."),
				TEXT("DXInit Error"), MB_OK | MB_ICONERROR);
		return 0;
	}
#elif defined(DX_NATIVE_WINDOWS) && defined(_CONSOLE)
	if (!DXInitializeWindows(GetModuleHandle(NULL))) {
			MessageBox(NULL, TEXT("Could not initialize windows. Now exiting."),
				TEXT("DXInit Error"), MB_OK | MB_ICONERROR);
		return 0;
	}
#endif

    signal(SIGSEGV, sig);

#if defined(DX_NATIVE_WINDOWS) && defined(_WINDOWS)
    {
        int status = DXmain(argc, argv, envp);
        for (i = 0; i < argc; ++i)
            free(argv[i]);
        free(argv);
        return status;
    }
#else
    return DXmain(argc, argv, envp);
#endif
}

