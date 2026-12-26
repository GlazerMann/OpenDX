/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include "../base/defines.h"


#if defined(HAVE_MALLOC_H)
#include <malloc.h>
#endif
#include <string.h>

#include "dxlP.h"

/*
 * Effectively "reset" the server.  Unfortunately, the effects of this
 * are different depending on whether we are dxui- or dxexec-connected.
 * When dxui-connected, the UI will stop execution, flush the cache 
 * and reload all the referenced variables.  
 * When dxexec-connected, we stop execution, flush the cache,
 * and the DXLink application must reload all the referenced variables.
 * 
 * Solution: For now just expose the dxui-connected function by naming
 * 	this function uiDXLResetServer() instead of DXLResetServer().
 * 
 */
DXLError
uiDXLResetServer(DXLConnection *conn)
{
    int sts;
    if (conn->dxuiConnected) {
	DXLEndExecution(conn);
        sts = DXLSend(conn, "reset");
    } else  {
        /*
         *  Be sure we have the executives attention.
         */
	sts = DXLSendImmediate(conn, "sync");
        if (sts) {
	    /*
	     * Stop an execution, in case one is in progress. 
	     */
	    DXLEndExecution(conn);

	    /*
	     * Clear the executives cache (this is what we are really
 	     * after).
	     */
	    DXLSend(conn, "Executive(\"flush cache\");\n");
	    sts = DXLSendImmediate(conn, "sync");
        } 
    }

    return sts;

}
DXLError
DXLLoadVisualProgram(DXLConnection *conn, const char *file)
{
    int sts;
    char *buffer = conn->dxuiConnected
        ? _dxl_Format("open network %s", file)
        : _dxl_Format("include \"%s\"", file);
    if (!buffer)
        return ERROR;

    if (conn->dxuiConnected) {
        sts = DXLSend(conn, buffer);
    } else  {
        /*
         * We must sync, before we do the include to be sure that we
         * get a non-zero packet id on subsequent DXLSync() calls.
         * FIXME: Is it sufficient to do a sync only when conn->id == 0 or
         *      to initialize conn->id = 1.
         */
        if (DXLSync(conn)) {
            sts = DXLSendUnpacketized(conn, buffer);
            /*
             * FIXME: stop the program from executing.
             */
            if (sts)
                DXLSync(conn); /* wait for the program to finish executing */
        } else
            sts = ERROR;

    }

    FREE(buffer);
    return sts;

}

DXLError
exDXLLoadScript(DXLConnection *conn, const char *file)
{
    if (conn->dxuiConnected)
        return ERROR;
    return DXLLoadVisualProgram(conn, file);
}

/*
 * Load a configuration file.
 * Currently only meaningful when connected to dxui.
 */
DXLError
uiDXLLoadConfig(DXLConnection *conn, const char *file)
{
    int sts;

    if (conn->dxuiConnected) {
        char *buffer = _dxl_Format("open config %s", file);
        if (!buffer)
            return ERROR;
        sts = DXLSend(conn, buffer);
        FREE(buffer);
    } else {
        sts = 0;
    }
    return sts;
}
