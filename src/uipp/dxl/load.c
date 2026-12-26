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

int
DXLLoadMacroFile(DXLConnection *conn, const char *file)
{
    char *buffer = _dxl_Format("load macroFile %s", file);
    int sts;

    if (!buffer)
        return ERROR;
    sts = DXLSend(conn, buffer);
    FREE(buffer);
    return sts;
}

int
DXLLoadMacroDirectory(DXLConnection *conn, const char *dir)
{
    char *buffer = _dxl_Format("load macroDirectory %s", dir);
    int sts;

    if (!buffer)
        return ERROR;
    sts = DXLSend(conn, buffer);
    FREE(buffer);
    return sts;
}
