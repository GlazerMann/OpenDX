/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>


#include <dx/dx.h>
#include "path.h"
#include "utils.h"


#define	EX_MAXPATH	4096
#define	EX_I_SEP	':'		/* instance #   separator	*/
#define	EX_M_SEP	'/'		/* macro/module separator	*/
#define	EX_END		'\000'		/* NULL				*/
#define	EX_NUM_LEN	11		/* max printable length of int	*/
#define	EX_PATHLEN(l)	((l)+EX_NUM_LEN+3)	/* chars to add path	*/


char
*_dxf_ExPathStrPrepend (char *name, int instance, char *path)
{
    static char localPath[EX_MAXPATH];
    int written = snprintf(localPath, sizeof(localPath), "%c%s%c%d%s",
                           EX_M_SEP, name, EX_I_SEP, instance, path ? path : "");
    if (written < 0 || (size_t)written >= sizeof(localPath)) {
        DXSetError(ERROR_BAD_PARAMETER, "executive path is too long");
        return NULL;
    }
    return localPath;
}
