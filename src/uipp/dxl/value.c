/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include "../base/defines.h"


#include <string.h>
#include <ctype.h>
#if defined(HAVE_MALLOC_H)
#include <malloc.h>
#endif

#include "dxlP.h"
#include "dict.h"

typedef struct handler_data{
    DXLValueHandler 	handler;
    const void		*data;
} HandlerData;

#if 0
static HandlerData *NewHandlerData(DXLValueHandler
                                        handler, const void *data)
{
    HandlerData *hd = (HandlerData*)MALLOC(sizeof(HandlerData));
    if (!hd)
        return NULL;

    hd->handler = handler;
    hd->data = data;

    return hd;
}
#endif

static void DeleteHandlerData(HandlerData *hd)
{
    if (hd)
        FREE(hd);
}
static void DictDeleteHandlerData(void *data)
{
    DeleteHandlerData((HandlerData*)data);
}


/* Values are borrowed from the packet for the duration of the callback. */
static char *link_value_token = "LINK:  DXLOutput VALUE";

static void
SystemValueHandler(DXLConnection *conn, const char *msg, void *data)
{
    const char *prefix = link_value_token, *start;
    char *varname, *value;
    size_t len;
    HandlerData *hd;

    if (!msg || !conn->valueHandlerDict)
        return;
    /* Preserve the original scanf whitespace matching in the prefix. */
    while (*prefix) {
        if (isspace((unsigned char)*prefix)) {
            while (isspace((unsigned char)*prefix)) ++prefix;
            while (isspace((unsigned char)*msg)) ++msg;
        } else if (*prefix++ != *msg++) {
            return;
        }
    }
    if (!isspace((unsigned char)*msg))
        return;
    while (isspace((unsigned char)*msg)) ++msg;
    start = msg;
    while (*msg && !isspace((unsigned char)*msg)) ++msg;
    len = msg - start;
    if (!len)
        return;
    varname = (char *)MALLOC(len + 1);
    if (!varname)
        return;
    memcpy(varname, start, len);
    varname[len] = '\0';
    while (isspace((unsigned char)*msg)) ++msg;
    hd = (HandlerData*)DictFind(conn->valueHandlerDict, varname);
    if (hd) {
        /* Callbacks historically receive a private value buffer. */
        value = (char *)MALLOC(strlen(msg) + 1);
        if (value) {
            strcpy(value, msg);
            (hd->handler)(conn, varname, value, (void*)hd->data);
            FREE(value);
        }
    }
    FREE(varname);
}

static DXLError InitializeValueHandler(DXLConnection *conn)
{
    DXLPacketTypeEnum ptype; 
 
    conn->valueHandlerDict = NewDictionary();
    if (!conn->valueHandlerDict)
	return ERROR;

    if (conn->majorVersion > 2)
	ptype = PACK_LINK;
    else
	ptype = PACK_INFO;

    if (!_dxl_SetSystemHandlerString(conn, ptype, link_value_token, 
					SystemValueHandler, NULL)) {
        DeleteDictionary(conn->valueHandlerDict);
        conn->valueHandlerDict = NULL;
        return ERROR;
    }

    return OK;
}
/*
 * Install a handler for the value that has been given the name 'name'.
 * One handler is allowed per named value.
 * Return 0 on error, non-zero on success.
 */
DXLError
DXLSetValueHandler(DXLConnection *conn, const char *varname,
			DXLValueHandler handler, const void *data)
{
    HandlerData *hd;

    if (!conn->valueHandlerDict && !InitializeValueHandler(conn)) 
	return ERROR;

    hd = (HandlerData*)MALLOC(sizeof(HandlerData));
    if (!hd)
	return ERROR;

    hd->handler = handler;
    hd->data = data;
    if (!DictInsert(conn->valueHandlerDict,varname,hd, DictDeleteHandlerData)) {
	FREE(hd);
 	return ERROR;
    }

    return OK;

}
/*
 * Remove the handler for the value  that has been given the name 'name'.
 * Return 0 on error, non-zero on success.
 */
DXLError
DXLRemoveValueHandler(DXLConnection *conn, const char *name)
{
    if (!conn->valueHandlerDict) 
	return OK;

    if (DictFind(conn->valueHandlerDict,name)) {
	DictDelete(conn->valueHandlerDict,name);
 	return OK;
    }

    return ERROR;
}


DXLError
DXLSetValue(DXLConnection *conn, const char *var, const char *value)
{
    int sts;
    char *buffer;

    if (conn->dxuiConnected) {
        buffer = conn->majorVersion <= 2
            ? _dxl_Format("set receiver %s = %s", var, value)
            : _dxl_Format("set value %s = %s", var, value);
        if (!buffer)
            return ERROR;
        sts = DXLSend(conn, buffer);
    } else {
        buffer = _dxl_Format("\"%s\"", var);
        if (!buffer)
            return ERROR;
        char *args[] = {buffer, (char *)value, NULL};
        sts = exDXLExecuteOnceNamedWithArgsV(conn, "SetDXLInputNamed", args);
    }

    FREE(buffer);
    return sts;
}

DXLError
DXLSetInteger(DXLConnection *conn, const char *gvarname, const int value)
{
    char buf[128];
    int length = snprintf(buf, sizeof(buf), "%d",value);
    if (length < 0 || (size_t)length >= sizeof(buf))
        return ERROR;
    return DXLSetValue(conn,gvarname,buf);
}

DXLError
DXLSetScalar(DXLConnection *conn, const char *gvarname, const double value)
{
    char buf[128];
    int length = snprintf(buf, sizeof(buf), "%.17g", value);
    if (length < 0 || (size_t)length >= sizeof(buf))
        return ERROR;
    return DXLSetValue(conn,gvarname,buf);
}
DXLError
DXLSetString(DXLConnection *conn, const char *gvarname, const char *value)
{
    int r;
    char *buffer = _dxl_Format("\"%s\"",value);

    if (!buffer)
        return ERROR;
    r = DXLSetValue(conn,gvarname,buffer);
    FREE(buffer);
    return r;
}

DXLError
DXLSetInputValue(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const char *value)
{
    char *varname = _dxl_Format("%s_%s_%d_in_%d", macro, module, instance, number);
    int sts;

    if (!varname)
        return ERROR;
    sts = DXLSetValue(conn, varname, value);
    FREE(varname);
    return sts;
}

DXLError
DXLSetInputInteger(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const int value)
{
    char buf[128];
    int length = snprintf(buf, sizeof(buf), "%d",value);
    if (length < 0 || (size_t)length >= sizeof(buf))
        return ERROR;
    return DXLSetInputValue(conn,macro,module,instance,number,buf);
}

DXLError
DXLSetInputScalar(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const double value)
{
    char *buffer = _dxl_Format("%.17g", value);
    int sts;

    if (!buffer)
        return ERROR;
    sts = DXLSetInputValue(conn, macro, module, instance, number, buffer);
    FREE(buffer);
    return sts;
}
DXLError
DXLSetInputString(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const char *value)
{
    int r;
    char *buffer = _dxl_Format("\"%s\"",value);

    if (!buffer)
        return ERROR;
    r = DXLSetInputValue(conn,macro,module,instance,number,buffer);
    FREE(buffer);
    return r;
}

DXLError
DXLSetOutputValue(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const char *value)
{
    char *varname = _dxl_Format("%s_%s_%d_out_%d", macro, module, instance, number);
    int sts;

    if (!varname)
        return ERROR;
    sts = DXLSetValue(conn, varname, value);
    FREE(varname);
    return sts;
}

DXLError
DXLSetOutputInteger(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const int value)
{
    char buf[128];
    int length = snprintf(buf, sizeof(buf), "%d",value);
    if (length < 0 || (size_t)length >= sizeof(buf))
        return ERROR;
    return DXLSetOutputValue(conn,macro,module,instance,number,buf);
}

DXLError
DXLSetOutputScalar(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const double value)
{
    char buf[128];
    int length = snprintf(buf, sizeof(buf), "%.17g", value);
    if (length < 0 || (size_t)length >= sizeof(buf))
        return ERROR;
    return DXLSetOutputValue(conn,macro,module,instance,number,buf);
}
DXLError
DXLSetOutputString(DXLConnection *conn,
    const char *macro, const char *module, const int instance, const int number,
    const char *value)
{
    int r;
    char *buffer = _dxl_Format("\"%s\"",value);

    if (!buffer)
        return ERROR;
    r = DXLSetOutputValue(conn,macro,module,instance,number,buffer);
    FREE(buffer);
    return r;
}
