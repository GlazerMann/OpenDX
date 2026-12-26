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

DXLError
uiDXLSaveVisualProgram(DXLConnection *conn, const char *file)
{
    int sts;

    if (conn->dxuiConnected)
    {
	char *buffer = _dxl_Format("save network %s", file);
	if (!buffer)
	    return ERROR;
	sts = DXLSend(conn, buffer);
	FREE(buffer);
    }
    else
    {
	_DXLError(conn, "saving visual programs  requires a UI connection");
	sts = ERROR;
    }
	
    return sts;
}
