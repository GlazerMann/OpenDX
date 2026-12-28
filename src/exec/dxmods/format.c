/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>



#include <stdio.h>
#include <ctype.h>
#include <string.h>
#include <dx/dx.h>


#define MAXPARMS   22
#define MAXP       120
#define MAXLEN      2000

/* Check space before writing, including the final terminator. */
#define APPEND_CHAR(ch) do { \
    if (bp == buffer + MAXLEN) \
        goto too_long; \
    *bp++ = (ch); \
} while (0)

#define APPEND_VALUE(value) do { \
    size_t remaining = sizeof(buffer) - (bp - buffer); \
    int written = snprintf(bp, remaining, format, (value)); \
    if (written < 0 || (size_t)written >= remaining) \
        goto too_long; \
    bp += strlen(bp); \
} while (0)

static Object format_object(Object *o, char *format);
static Object format_field(Object *o, char *format);
static String format_one(Object *in, char *format);

static int tohex(char c);


Error
m_Format(Object *in, Object *out)
{
    char *cp;

    out[0] = NULL;

    if (!in[0]) {
	DXSetError(ERROR_BAD_PARAMETER, "#10000", "template string");
	return ERROR;
    }

    if (!DXExtractString(in[0], &cp)) {
	DXSetError(ERROR_BAD_PARAMETER, "#10200", "template");
	return ERROR;
    }
    
    
    /* if all inputs are arrays or strings, just do a single format.
     * else, copy the inputs and recurse.  (needs code here)
    out[0] = format_object(in+1, cp);
     */
    
    out[0] = (Object)format_one(in+1, cp);
    
    return (out[0] ? OK : ERROR);
}

/*
static Error sigh.
 */

static Object format_object(Object *o, char *format)
{
    Object newo, subo;
    Matrix m;
    Object subo2;
    int fixed, z;
    int i;
    
    if (o[0] == NULL)
	return (Object)format_one(o, format);

    
    switch (DXGetObjectClass(o[0])) {
      case CLASS_GROUP:
	/* for each member */
	for (i=0; (subo = DXGetEnumeratedMember((Group)*o, i, NULL)); i++) {
	    if (!format_object(&subo, format))
		continue;
	}
	break;
	
      case CLASS_FIELD:
	/* even empty fields have to be copied */
	if (DXEmptyField((Field)*o))
	    return DXCopy(*o, COPY_STRUCTURE);
	
	if (!(newo = DXCopy(*o, COPY_STRUCTURE)))
            return NULL;
	
	if (!(*o = (Object)format_field(&newo, format))) {
	    DXDelete(newo);
	    return NULL;
	}
	break;

      case CLASS_STRING:
      case CLASS_ARRAY:
	return (Object)format_one(o, format);

      case CLASS_XFORM:
	if (!DXGetXformInfo((Xform)*o, &subo, &m))
	    return NULL;

	if (!(newo=format_object(&subo, format)))
	    return NULL;

	*o = (Object)DXNewXform(newo, m);
	break;


      case CLASS_SCREEN:
	if (!DXGetScreenInfo((Screen)*o, &subo, &fixed, &z))
	    return NULL;

	if (!(newo=format_object(&subo, format)))
	    return NULL;

	*o = (Object)DXNewScreen(newo, fixed, z);
	break;


      case CLASS_CLIPPED:
	if (!DXGetClippedInfo((Clipped)*o, &subo, &subo2))
	    return NULL;

	if (!(newo=format_object(&subo, format)))
	    return NULL;

	*o = (Object)DXNewClipped(newo, subo2);
	break;

	
      default:
	/* any remaining objects can't contain fields, so we can safely
	 *  pass them through unchanged.
	 */
	break;

    }

    return *o;

}


static Object format_field(Object *in, char *cp)
{

    /* get the data component and alloc space for a list of str ptrs. */
    
    /* for each entry, call format_one and collect the strings. */
    
    /* call makestringlist and make that the new data component */

    return (Object)format_one(in, cp);
}  


static String format_one(Object *in, char *cp)
{
    int input;
    int nitems;
    int i, num;
    float f;
    double d;
    char buffer[MAXLEN + 1];
    char *bp;
    char *s;
    char format[256];
    Type type;
    void *p = NULL;
    const char *spec;

    input = 0;
    bp = buffer;
    while (*cp) {
	switch (*cp) {
	  case '%':
	    cp++;
	    /* 
	     * check for %% - formats as a single percent sign.
	     */
	    if (*cp == '%') {
		APPEND_CHAR(*cp++);
		break;
	    }
	    /*
	     * copy format control information (eg. "%3.2f", copy "%3.2")
	     */
	    spec = cp - 1;
	    if (*cp == '-')
		cp++;
	    while (isdigit((unsigned char)*cp))
		cp++;
	    if (*cp == '.') {
		cp++;
		while (isdigit((unsigned char)*cp))
		    cp++;
	    }
	    if ((size_t)(cp - spec) > sizeof(format) - 2) {
		DXSetError(ERROR_BAD_PARAMETER, "format specifier is too long");
		return NULL;
	    }
	    i = cp - spec;
	    memcpy(format, spec, i);
	    /*
	     * process specific formatting command
	     */
	    switch (*cp) {
	      /*
	       * string (%s)
	       */
	      case 's':
		format[i++] = 's';
		format[i] = '\0';
		if (!DXExtractNthString(in[input], 0, &s)) {
		    DXSetError(ERROR_BAD_PARAMETER, "#10000", "string");
		    return ERROR;
		}

		for (i = 0; DXExtractNthString(in[input], i, &s); i++) {
		    if (i > 0) {
			APPEND_CHAR(' ');
		    }
		    APPEND_VALUE(s);
		}
		input++;
		cp++;
		break;

	      /*
	       * character (%c)
	       */
	      case 'c':
		format[i++] = 'c';
		format[i] = '\0';
		if (DXExtractNthString(in[input], 0, &s)) {
		    for (i = 0; DXExtractNthString(in[input], i, &s); i++) {
			if (i > 0) {
			    APPEND_CHAR(' ');
			}
			APPEND_VALUE(s[0]);
		    }
		} else if (DXExtractInteger(in[input], &i)) {
		    APPEND_VALUE(i);
		}
		else if (DXQueryParameter(in[input], TYPE_INT, 1, &nitems)) {
		    int *ip;
		    
		    p = ip = (int *)DXAllocateLocal(sizeof(int) * nitems);
		    if (ip == NULL)
			return ERROR;

		    if (!DXExtractParameter(in[input], TYPE_INT, 1, nitems,
					  (Pointer)ip)) {
			DXFree((Pointer)ip);
			DXErrorReturn(ERROR_INTERNAL, 
				    "couldn't extract integer list");
		    }
		    APPEND_CHAR('{');
		    APPEND_CHAR(' ');
		    for(i = 0; i < nitems * 1; i++) {
			APPEND_VALUE(ip[i]);
			APPEND_CHAR(' ');
		    }
		    APPEND_CHAR('}');
		    DXFree((Pointer)ip);
		    p = NULL;
		}
		else {
		    DXSetError(ERROR_BAD_PARAMETER, "#10000", "character");
		    return ERROR;
		}


		input++;
		cp++;
		break;

	      /*
	       * integer (%d)
	       */
	      case 'd':
		format[i++] = 'd';
		format[i] = '\0';
		if (DXExtractInteger(in[input], &i)) {
		    APPEND_VALUE(i);
		}
		else if (DXQueryParameter(in[input], TYPE_INT, 1, &nitems)) {
		    int *ip;
		    
		    p = ip = (int *)DXAllocateLocal(sizeof(int) * nitems);
		    if (ip == NULL)
			return ERROR;

		    if (!DXExtractParameter(in[input], TYPE_INT, 1, nitems,
					  (Pointer)ip)) {
			DXFree((Pointer)ip);
			DXErrorReturn(ERROR_INTERNAL, 
				    "couldn't extract integer list");
		    }
		    APPEND_CHAR('{');
		    APPEND_CHAR(' ');
		    for(i = 0; i < nitems * 1; i++) {
			APPEND_VALUE(ip[i]);
			APPEND_CHAR(' ');
		    }
		    APPEND_CHAR('}');
		    DXFree((Pointer)ip);
		    p = NULL;
		}
		else {
		    DXSetError(ERROR_BAD_PARAMETER, "#10000", "integer");
		    return ERROR;
		}

		input++;
		cp++;
		break;

	      /*
	       * float or double (%f, %e or %g)
	       */
	      case 'e':
	      case 'f':
	      case 'g':
		format[i++] = *cp;
		format[i] = '\0';
		if (DXExtractFloat(in[input], &f)) {
		    APPEND_VALUE(f);
		} 
		else if (DXExtractParameter(in[input],TYPE_DOUBLE,0,1,&d)) {
		    APPEND_VALUE(d);
		}
		else if (DXQueryParameter(in[input], TYPE_DOUBLE, 1, &nitems)) {
		    if (DXQueryParameter(in[input], TYPE_FLOAT, 1, &nitems)) {
		       type=TYPE_FLOAT;
		       p = DXAllocateLocal(sizeof(float) * nitems);
		    }
		    else {
		       type = TYPE_DOUBLE;
		       p = DXAllocateLocal(sizeof(double) * nitems);
		    }

		    if (p == NULL)
			return ERROR;

		    if (!DXExtractParameter(in[input], type, 1,
					  nitems, (Pointer)p)) {
			DXFree((Pointer)p);
			DXErrorReturn(ERROR_INTERNAL, 
				    "couldn't extract float list");
		    }
		    APPEND_CHAR('{');
		    APPEND_CHAR(' ');
		    for(i=0; i<nitems*1; i++)
			{
			    if (type==TYPE_FLOAT)
			        APPEND_VALUE(((float *)p)[i]);
			    else
			        APPEND_VALUE(((double *)p)[i]);
			    APPEND_CHAR(' ');
			}
		    APPEND_CHAR('}');
		    DXFree((Pointer)p);
		    p = NULL;
		} 
		else if (DXQueryParameter(in[input], TYPE_DOUBLE, 2, &nitems)) {
		    if (DXQueryParameter(in[input], TYPE_FLOAT, 2, &nitems)) {
		        type = TYPE_FLOAT;
			p = DXAllocateLocal(sizeof(float) * 2 * nitems);
		    }
		    else {
		        type = TYPE_DOUBLE; 
		        p = DXAllocateLocal(sizeof(double) * 2 * nitems);
		    }

		    if (p == NULL)
			return ERROR;

		    if (!DXExtractParameter(in[input], type , 2,
					  nitems, (Pointer)p)) {
			DXFree((Pointer)p);
			DXErrorReturn(ERROR_INTERNAL,
				    "couldn't extract vector list");
		    }
		    if (nitems > 1) {
			APPEND_CHAR('{');
			APPEND_CHAR(' ');
		    }
		    for(i = 0; i < nitems; i++) {
			APPEND_CHAR('[');
		        if (type == TYPE_FLOAT)
			    APPEND_VALUE(((float *)p)[i*2]);
			else
			    APPEND_VALUE(((double *)p)[i*2]);
			APPEND_CHAR(',');
			APPEND_CHAR(' ');
		        if (type == TYPE_FLOAT)
			    APPEND_VALUE(((float *)p)[i*2 + 1]);
			else
			    APPEND_VALUE(((double *)p)[i*2 + 1]);
			APPEND_CHAR(']');
			if (nitems > 1)
			    APPEND_CHAR(' ');
		    }
		    if (nitems > 1)
			APPEND_CHAR('}');

		    DXFree((Pointer)p);
		    p = NULL;
		} 
		else if (DXQueryParameter(in[input], TYPE_FLOAT, 3, &nitems)) {
		    if (DXQueryParameter(in[input], TYPE_FLOAT, 3, &nitems)) {
		        type = TYPE_FLOAT;
			p = DXAllocateLocal(sizeof(float) * 3 * nitems);
		    }
		    else {
		        type = TYPE_DOUBLE; 
		        p = DXAllocateLocal(sizeof(double) * 3 * nitems);
		    }
		    
		    if (p == NULL)
			return ERROR;

		    if (!DXExtractParameter(in[input], type, 3,
					  nitems, (Pointer)p)) {
			DXFree((Pointer)p);
			DXErrorReturn(ERROR_INTERNAL,
				    "couldn't extract vector list");
		    }
		    if (nitems > 1) {
			APPEND_CHAR('{');
			APPEND_CHAR(' ');
		    }
		    for(i = 0; i < nitems; i++) {
			APPEND_CHAR('[');
		        if (type == TYPE_FLOAT)
			    APPEND_VALUE(((float *)p)[i*3]);
			else
			    APPEND_VALUE(((double *)p)[i*3]);
			APPEND_CHAR(',');
			APPEND_CHAR(' ');
		        if (type == TYPE_FLOAT)
			    APPEND_VALUE(((float *)p)[i*3 + 1]);
			else
			    APPEND_VALUE(((double *)p)[i*3 + 1]);
			APPEND_CHAR(',');
			APPEND_CHAR(' ');
		        if (type == TYPE_FLOAT)
			    APPEND_VALUE(((float *)p)[i*3 + 2]);
			else
			    APPEND_VALUE(((double *)p)[i*3 + 2]);
			APPEND_CHAR(']');
			if (nitems > 1)
			    APPEND_CHAR(' ');
		    }
		    if (nitems > 1)
			APPEND_CHAR('}');
		    
		    DXFree((Pointer)p);
		    p = NULL;
		}
		else {
		    DXSetError(ERROR_BAD_PARAMETER, "#10000", 
			     "floating point number");
		    return ERROR;
		}
		input++;
		cp++;
		break;
		
	      /* 
	       * any other character following a % is copied through unchanged,
	       *  and doesn't update the arg count.
	       */
	      case '\0':
		break;
	      default:
		APPEND_CHAR(*cp++);
		break;
	    }
            if (input >= MAXPARMS) {
                DXSetError(ERROR_BAD_PARAMETER, 
                         "too many substitution characters");
                return ERROR;
            }
	    break;
	    
	  case '\\':
	    cp++;
	    /* 
	     * check for \\ - formats as a real backslash
	     */
	    if (*cp == '\\') {
		APPEND_CHAR(*cp++);
		break;
	    }
	    /* 
	     * other things which can follow a backslash...
	     */
	    switch (*cp) {
	      /* the standard escapes */
	      case 'a':  APPEND_CHAR('\a'); 	cp++;  break;
	      case 'b':  APPEND_CHAR('\b'); 	cp++;  break;
	      case 'f':  APPEND_CHAR('\f');	cp++;  break;
	      case 'n':  APPEND_CHAR('\n');	cp++;  break;
	      case 'r':  APPEND_CHAR('\r');	cp++;  break;
	      case 't':  APPEND_CHAR('\t');	cp++;  break;
	      case 'v':  APPEND_CHAR('\v');	cp++;  break;
	      case '\\': APPEND_CHAR('\\');	cp++;  break;
	      case '"':  APPEND_CHAR('"');	cp++;  break;
	      case '\'': APPEND_CHAR('\'');	cp++;  break;
	      case '?':  APPEND_CHAR('?');	cp++;  break;

              /* hex codes - 0, 1 or 2 digits */
	      case 'x':
		cp++;
		if (!isxdigit(*cp)) {
		    APPEND_CHAR('x');
		    break;
		} 
		num = tohex(*cp++);
		if (isxdigit(*cp)) {
		    num <<= 4;
		    num += tohex(*cp++);
		}
		APPEND_CHAR((char)num);
		break;

	      /* octal codes - 1, 2 or 3 digits */
	      case '0': case '1': case '2': 
	      case '3': case '4': case '5': 
	      case '6': case '7': 
		num = (uint)(*cp++) - (uint)'0';
		for (i=0; i<2; i++) {
		    char tc = *cp;
		    if (isdigit(tc) && tc != '8' && tc != '9') {
			num <<= 3;
			num += (uint)(*cp++) - (uint)'0';
		    }
		}
		APPEND_CHAR((char)num);
		break;
		
	      /* end of file */
	      case (char)EOF:
		APPEND_CHAR('\0');
		break;

	      /* escaped end of line */
	      case '\n':
		cp++;
		break;

		/* any other char */
	      case '\0':
		break;
	      default:
		APPEND_CHAR(*cp++);
		break;
	    }  
	    break;
	    
	    /*
	     * any character in the string which isn't preceeded by % gets
	     *  copied here unchanged.
	     */
	  default:
	    APPEND_CHAR(*cp++);
	    break;
	}
    }

    *bp = '\0';

    return (String)DXNewString(buffer);

too_long:
    DXFree(p);
    DXSetError(ERROR_BAD_PARAMETER,
               "formatted output exceeds maximum format buffer length");
    return NULL;
}


/* check 'c' before calling this with isxdigit() because this does no
 * error checking.
 */
static int tohex(char c)
{
    /* A-F */
    if (isupper(c))
        return 10 + (uint)(c) - (uint)'A';

    /* a-f */
    if (islower(c))
        return 10 + (uint)(c) - (uint)'a';

    /* 0-9 */
    return (uint)(c) - (uint)'0';

}
