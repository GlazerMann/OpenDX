<!-- SPDX-License-Identifier: MIT -->
# Legacy help graphics inventory

The built-in help topics in `help/dxall*` and the HTML manuals are separate
versions of the original documentation. The former included 120 explicit
"Graphics omitted" notices. The original GIFs in `html/images/` can be reused
for all 120 of those notices.

[help-graphics.tsv](help-graphics.tsv) records each legacy file and reference
anchor, the corresponding HTML page and figure anchor, and the GIF basename.
The stable anchor stems, rather than printed figure numbers, identify the
corresponding figures: the numbering differs between the manuals. The same
image can legitimately be used in several topics.

The illustration for `dxall438` (`macicon97`) is `mapdform.gif`. Despite
the historical filename and legacy caption, the screenshot clearly shows
the BandColors macro, consistent with the HTML caption. The native topic
therefore uses BandColors in its description and caption. For the mesh
array (`mesha32`), the primary figure is `xmesha.gif`; the additional
`txtmesh.gif` illustrates the subsequent explanatory text, not the numbered
figure. The inventory does not cover other inline diagrams omitted without an
explicit notice, nor does it import graphics from external PDFs.

## Native rendering

Native topics use `#!Gfilename.gif` to reference a GIF in the installed
`html/images/` directory. The existing HTML manuals and GIF assets are not
changed. The native viewer loads single-frame, opaque GIFs through giflib 5.1+
on TrueColor X11 visuals and embeds the resulting pixmap in MultiText. Large
figures are scaled to fit the text window when loaded. Install the giflib
development package (e.g. `libgif-dev` on Debian/Ubuntu) before configuring,
and leave HTML documentation installation enabled. Builds without giflib,
unsupported visuals, or missing GIFs show an explanatory fallback; HTML help
remains available using `DX_WEB_BROWSER`.
