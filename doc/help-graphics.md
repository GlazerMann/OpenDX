<!-- SPDX-License-Identifier: MIT -->
# Legacy help graphics inventory

The built-in help topics in `help/dxall*` and the HTML manuals are separate
versions of the original documentation. The former included 120 explicit
"Graphics omitted" notices. The original GIFs in `html/images/` can be reused
for 119 of those notices.

[help-graphics.tsv](help-graphics.tsv) records each legacy file and reference
anchor, the corresponding HTML page and figure anchor, and the GIF basename.
The stable anchor stems, rather than printed figure numbers, identify the
corresponding figures: the numbering differs between the manuals. The same
image can legitimately be used in several topics.

The remaining notice (`dxall438`, `macicon97`) is marked `-`: the legacy
caption names MapAndDeform, but the HTML caption names BandColors. Do not
restore that figure without checking the original illustration. For the mesh
array (`mesha32`), the primary figure is `xmesha.gif`; the additional
`txtmesh.gif` illustrates the subsequent explanatory text, not the numbered
figure. The inventory does not cover other inline diagrams omitted without an
explicit notice, nor does it import graphics from external PDFs.
