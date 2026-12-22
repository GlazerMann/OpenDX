/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include <X11/Shell.h>
#include <X11/StringDefs.h>
#include "help_gif.h"

int main(int argc, char **argv)
{
    XtAppContext app;
    Widget shell;
    unsigned int width, height;
    Pixmap pixmap;
    int i;

    shell = XtVaAppInitialize(&app, "HelpGifTest", NULL, 0,
                               &argc, argv, NULL,
                               XtNwidth, 320, XtNheight, 240, NULL);
    if (argc < 3) {
        fprintf(stderr, "Usage: %s HTML_DIR GIF [GIF ...]\n", argv[0]);
        return 2;
    }
    XtRealizeWidget(shell);

    pixmap = LoadHelpGif(shell, argv[1], "no-such-file.gif", &width, &height);
    assert(pixmap == None && width == 0 && height == 0);
    pixmap = LoadHelpGif(shell, argv[1], "../quikovx.gif", &width, &height);
    assert(pixmap == None && width == 0 && height == 0);

    for (i = 2; i < argc; ++i) {
        pixmap = LoadHelpGif(shell, argv[1], argv[i], &width, &height);
#ifdef EXPECT_GIF
        {
            Window root;
            int x, y;
            unsigned int w, h, border, depth;
            XImage *pixels;
            if (pixmap == None) {
                fprintf(stderr, "Failed to load %s\n", argv[i]);
                return 1;
            }
            assert(width > 0 && width <= 288 && height > 0);
            assert(XGetGeometry(XtDisplay(shell), pixmap, &root, &x, &y,
                                &w, &h, &border, &depth));
            assert(w == width && h == height);
            pixels = XGetImage(XtDisplay(shell), pixmap, 0, 0, w, h,
                               AllPlanes, ZPixmap);
            assert(pixels != NULL);
            /* quikovx is a black-on-white diagram: check actual drawing,
             * not just a successfully allocated blank pixmap. */
            if (!strcmp(argv[i], "quikovx.gif")) {
                unsigned long first = XGetPixel(pixels, 0, 0);
                int different = 0;
                for (y = 0; y < (int)h && !different; ++y)
                    for (x = 0; x < (int)w; ++x)
                        if (XGetPixel(pixels, x, y) != first) {
                            different = 1;
                            break;
                        }
                assert(different);
            }
            XDestroyImage(pixels);
            XFreePixmap(XtDisplay(shell), pixmap);
        }
#else
        assert(pixmap == None && width == 0 && height == 0);
#endif
    }
    XSync(XtDisplay(shell), False);
    XtDestroyWidget(shell);
    XtDestroyApplicationContext(app);
    return 0;
}
