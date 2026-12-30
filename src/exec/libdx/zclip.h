/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/
/*
 * Clipped vertices and faces always use float RGB and opacity buffers.
 * Decode the source item (including constants and delayed colors) before
 * interpolating.  Direct byte values use the renderer's 1/256 scale.
 */
static RGBColor
zclip_color(Pointer colors, const RGBColor *map, int is_byte, int constant, int i)
{
    if (constant)
        i = 0;
    if (map)
        return map[((const unsigned char *)colors)[i]];
    if (is_byte) {
        const unsigned char *c = (const unsigned char *)colors +
            (size_t)i * sizeof(RGBByteColor);
        RGBColor value = {c[0] / 256.0f, c[1] / 256.0f, c[2] / 256.0f};
        return value;
    }
    return ((const RGBColor *)colors)[i];
}

static RGBColor
zclip_blend(Pointer colors, const RGBColor *map, int is_byte, int constant,
            int i, int j, float a, float abar)
{
    RGBColor c1 = zclip_color(colors, map, is_byte, constant, i);
    if (constant)
        return c1;
    RGBColor c2 = zclip_color(colors, map, is_byte, 0, j);
    RGBColor value = {c1.r*abar + c2.r*a, c1.g*abar + c2.g*a,
                      c1.b*abar + c2.b*a};
    return value;
}

static float
zclip_opacity(Pointer opacities, const float *map, int is_byte, int constant, int i)
{
    if (constant)
        i = 0;
    if (map)
        return map[((const unsigned char *)opacities)[i]];
    if (is_byte)
        return ((const unsigned char *)opacities)[i] / 256.0f;
    return ((const float *)opacities)[i];
}

#define SPLIT(z1,z2, p1,p2, v1,v2) {\
    float a = (nearPlane-z1) / (z2-z1); /* XXX */\
    float abar = 1.0-a;\
    xpos->x = p1->x*abar + p2->x*a;\
    xpos->y = p1->y*abar + p2->y*a;\
    xpos->z = nearPlane;\
    xpos++;\
    if (interp_colors) {\
        if (fcolors)\
            *xfc++ = zclip_blend(fcolors, cmap, xf->fbyte, fcst, v1, v2, a, abar);\
        if (bcolors)\
            *xbc++ = zclip_blend(bcolors, cmap, xf->bbyte, bcst, v1, v2, a, abar);\
        if (opacities) {\
            float opacity1 = zclip_opacity(opacities, omap, xf->obyte, ocst, v1);\
            *xop++ = ocst ? opacity1 : opacity1*abar +\
                zclip_opacity(opacities, omap, xf->obyte, 0, v2)*a;\
        }\
    }\
    if (interp_normals) {\
	if (ncst) {\
	    xnrm->x = normals->x;\
	    xnrm->y = normals->y;\
	    xnrm->z = normals->z;\
	} else {\
	    Vector *n1 = normals + v1;\
	    Vector *n2 = normals + v2;\
	    xnrm->x = n1->x*abar + n2->x*a;\
	    xnrm->y = n1->y*abar + n2->y*a;\
	    xnrm->z = n1->z*abar + n2->z*a;\
	}\
	xnrm++;\
    }\
    nxpt++;\
}

#include <dxconfig.h>



#define ADDTRI(A,B,C) {\
    xtri->p = nxpt+(A);\
    xtri->q = nxpt+(B);\
    xtri->r = nxpt+(C);\
    if (!interp_colors) {\
        if (fcolors)\
            *xfc++ = zclip_color(fcolors, cmap, xf->fbyte, fcst, i);\
        if (bcolors)\
            *xbc++ = zclip_color(bcolors, cmap, xf->bbyte, bcst, i);\
        if (opacities)\
            *xop++ = zclip_opacity(opacities, omap, xf->obyte, ocst, i);\
    }\
    if (!interp_normals && normals) {\
	if (ncst) *xnrm++ = *normals;\
	else      *xnrm++ = normals[i];\
    }\
    if (indices)\
	xindices[nxtri] = indices[i];\
    xtri++;\
    nxtri++;\
}


#define ADDPT(v) {\
    *xpos++ = positions[v];\
    if (interp_colors) {\
        if (fcolors)\
            *xfc++ = zclip_color(fcolors, cmap, xf->fbyte, fcst, v);\
        if (bcolors)\
            *xbc++ = zclip_color(bcolors, cmap, xf->bbyte, bcst, v);\
        if (opacities)\
            *xop++ = zclip_opacity(opacities, omap, xf->obyte, ocst, v);\
    }\
    if (interp_normals) {\
	if (ncst) *xnrm++ = *normals;\
	else      *xnrm++ = normals[v];\
    }\
    nxpt++;\
}


#define TRYCLIP(z1,z2,z3, p1,p2,p3, v1,v2,v3)\
    if (z1>nearPlane) {\
	if (z2>nearPlane && z3>nearPlane)\
	    continue;\
	else if (z2>nearPlane) {\
	    SPLIT(z3,z1, p3,p1, v3,v1);		/*   3   */\
	    SPLIT(z3,z2, p3,p2, v3,v2);		/*  a b  */\
	    ADDPT(v3);				/* 1   2 */\
	    ADDTRI(-3,-2,-1);\
	} else if (z3>nearPlane) {\
	    SPLIT(z2,z3, p2,p3, v2,v3);		/*   2   */\
	    SPLIT(z2,z1, p2,p1, v2,v1);		/*  a b  */\
	    ADDPT(v2);				/* 3   1 */\
	    ADDTRI(-3,-2,-1);\
	} else {\
	    SPLIT(z1,z2, p1,p2, v1,v2);		/* 2   3 */\
	    SPLIT(z1,z3, p1,p3, v1,v3);		/*  a b  */\
	    ADDPT(v2);				/*   1   */\
	    ADDPT(v3);\
	    ADDTRI(-2,-3,-4);\
	    ADDTRI(-3,-2,-1);\
	}\
    }
