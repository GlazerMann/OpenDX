/* SPDX-License-Identifier: MIT */
#ifndef DX_HELP_GIF_H
#define DX_HELP_GIF_H

#include <X11/Intrinsic.h>
#include <X11/Xutil.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#if defined(HAVE_GIF_LIB_H) && defined(HAVE_LIBGIF)
#include <gif_lib.h>
#endif

#if defined(HAVE_LIBGIF) && defined(GIFLIB_MAJOR) && \
    (GIFLIB_MAJOR > 5 || (GIFLIB_MAJOR == 5 && GIFLIB_MINOR >= 1))

/* Scale an 8-bit sample into a contiguous TrueColor channel mask. */
static unsigned long HelpGifChannel(unsigned int value, unsigned long mask)
{
    unsigned int shift = 0;
    unsigned long max;
    if (!mask)
        return 0;
    while (!(mask & 1UL)) {
        mask >>= 1;
        ++shift;
    }
    max = mask;
    return (((value * max + 127UL) / 255UL) << shift);
}

/* Read a static, opaque GIF from the installed documentation. The caller
 * owns the returned pixmap. Unsupported visuals and missing or invalid
 * images return None, permitting the ordinary help text to remain usable.
 */
static Pixmap LoadHelpGif(Widget w, const char *htmlDir, const char *name,
                          unsigned int *width, unsigned int *height)
{
    Display *display = XtDisplay(w);
    Window window = XtWindow(w);
    XWindowAttributes attr;
    GifFileType *gif = NULL;
    SavedImage *frame;
    ColorMapObject *colors;
    XImage *image = NULL;
    Pixmap pixmap = None;
    GC gc = NULL;
    char path[4096];
    int length, error, x, y, sw, sh, dw, dh;
    size_t nameLen = strlen(name);

    *width = *height = 0;
    if (!htmlDir || nameLen < 5 || nameLen > 100 ||
        strcmp(name + nameLen - 4, ".gif") ||
        strspn(name, "abcdefghijklmnopqrstuvwxyz0123456789_-.") != nameLen ||
        strstr(name, "..") || !window ||
        !XGetWindowAttributes(display, window, &attr) ||
        attr.visual->class != TrueColor)
        return None;

    length = snprintf(path, sizeof(path), "%s/images/%s", htmlDir, name);
    if (length < 0 || (size_t)length >= sizeof(path))
        return None;
    gif = DGifOpenFileName(path, &error);
    if (!gif)
        return None;
    /* All shipped documentation GIFs are under 1024 pixels in either
     * dimension. Avoid constructing unexpectedly large X pixmaps. */
    if (gif->SWidth <= 0 || gif->SHeight <= 0 ||
        gif->SWidth > 2048 || gif->SHeight > 2048 ||
        DGifSlurp(gif) != GIF_OK || gif->ImageCount != 1)
        goto done;
    frame = &gif->SavedImages[0];
    colors = frame->ImageDesc.ColorMap ?
        frame->ImageDesc.ColorMap : gif->SColorMap;
    sw = frame->ImageDesc.Width;
    sh = frame->ImageDesc.Height;
    if (!colors || !frame->RasterBits || sw <= 0 || sh <= 0 ||
        sw != gif->SWidth || sh != gif->SHeight ||
        frame->ImageDesc.Left || frame->ImageDesc.Top)
        goto done;

    dw = sw;
    dh = sh;
    /* Keep large illustrations within the available text window. */
    if (attr.width > 64 && dw > attr.width - 32) {
        dw = attr.width - 32;
        dh = (sh * dw + sw / 2) / sw;
        if (dh < 1)
            dh = 1;
    }
    image = XCreateImage(display, attr.visual, attr.depth, ZPixmap,
                         0, NULL, dw, dh, 32, 0);
    if (!image)
        goto done;
    image->data = calloc((size_t)image->bytes_per_line, (size_t)dh);
    if (!image->data)
        goto done;
    for (y = 0; y < dh; ++y) {
        for (x = 0; x < dw; ++x) {
            int index = frame->RasterBits[(y * sh / dh) * sw + x * sw / dw];
            GifColorType color;
            unsigned long pixel;
            if (index >= colors->ColorCount)
                goto done;
            color = colors->Colors[index];
            pixel = HelpGifChannel(color.Red, image->red_mask) |
                    HelpGifChannel(color.Green, image->green_mask) |
                    HelpGifChannel(color.Blue, image->blue_mask);
            XPutPixel(image, x, y, pixel);
        }
    }
    pixmap = XCreatePixmap(display, window, dw, dh, attr.depth);
    if (!pixmap)
        goto done;
    gc = XCreateGC(display, pixmap, 0, NULL);
    if (!gc) {
        XFreePixmap(display, pixmap);
        pixmap = None;
        goto done;
    }
    XPutImage(display, pixmap, gc, image, 0, 0, 0, 0, dw, dh);
    *width = dw;
    *height = dh;

done:
    if (gc)
        XFreeGC(display, gc);
    if (image)
        XDestroyImage(image);
    DGifCloseFile(gif, &error);
    return pixmap;
}

#else

static Pixmap LoadHelpGif(Widget w, const char *htmlDir, const char *name,
                          unsigned int *width, unsigned int *height)
{
    (void)w;
    (void)htmlDir;
    (void)name;
    *width = *height = 0;
    return None;
}

#endif
#endif
