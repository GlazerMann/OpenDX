<!-- SPDX-License-Identifier: MIT -->
# Legacy C source templates

OpenDX keeps some hand-maintained C source templates in `src/exec/libdx/`.
The suffixes are intentional: they are neither standalone C translation units
nor compressed Unix files. The current tree has 24 `.X` class templates and
five `.Z` rendering templates.

## Class definitions (`.X`)

The shell script [class](../src/exec/libdx/class) and its AWK program
[class.awk](../src/exec/libdx/class.awk) implement the C object model.
The input combines directives such as `CLASS`, `SUBCLASS ... OF ...`,
`INCLUDE`, `DEFINES`, `DEFINESC` and `IMPLEMENTS` with ordinary C
declarations. `INCLUDE` recursively includes a superclass template.

For each template, `class -h` emits a header containing declarations and
object structures; `class -c` emits a translation unit containing class
vectors, method dispatchers, default unimplemented-method handlers and
class-query routines as appropriate. This implements inheritance and dynamic
dispatch in C. For example, `arrayClass.X` produces `arrayClass.h` and
`arrayClass.c`. Method implementations can live in ordinary C files such
as `array.c`.

## Rendering templates (`.Z`)

| Input | Generated source | Area |
| --- | --- | --- |
| `buffer.Z` | `buffer.c` | Rendering buffers |
| `lbshade.Z` | `lbshade.c` | Shading and lighting |
| `plane.Z` | `plane.c` | Image-plane compositing and resampling |
| `quad.Z` | `quad.c` | Quadrilateral rasterization |
| `triangle.Z` | `triangle.c` | Triangle rasterization |

The rendering templates use the configured C preprocessor, `sed` and `tr`
to expand macros and reconstruct C source. Dollar signs in macro bodies mark
line breaks to be restored after expansion. Numbered placeholders such as
`INCLUDE1`, `INCLUDE2`, `INCLUDE3` and `DEFINE3` delay directives to the
appropriate preprocessing pass. Triangle and quadrilateral generation use
three passes and share macros in `triangles.h`. Do not replace these
placeholders or strip the line markers as a formatting change.

## Building and inspecting the output

The inventory and build dependencies are in
[Makefile.am](../src/exec/libdx/Makefile.am); the generation recipes are in
[local.mk.in](../src/exec/libdx/local.mk.in). After bootstrapping with
`autoreconf -fi` and configuring (see the [INSTALL guide](../INSTALL)),
a normal build generates the sources and headers before compilation.

For example, from the repository root after configuring in a directory
named `build`, generate a selection without building the full executive:

```sh
make -C build/src/exec/libdx arrayClass.h arrayClass.c triangle.c
```

For an in-tree configuration, use `src/exec/libdx` in place of
`build/src/exec/libdx`. The generated files are build outputs and the
library's clean rules remove them.

## Editing and reviewing

- Fix the original `.X` or `.Z` template (or its generator/shared headers),
  not the generated files. Generated code may be removed or overwritten.
- Include `.X` and `.Z` in source searches, including security reviews.
  For example, `git grep -n -E 'strcpy|sprintf|sscanf' -- '*.c' '*.C' '*.h' '*.X' '*.Z'`.
- A compiler or CodeQL diagnostic and coverage report may refer to the
  generated C file or a generated line number. Trace its function or macro
  back to the template before fixing it. A source search alone is not a
  substitute for compiler-based analysis of the generated code.
- Review affected generated code and run the normal build and relevant
  executive tests. Avoid committing generated files or running an ordinary C
  formatter on the template directives.
- Preserve the original IBM licensing headers in these legacy files.

The uppercase `.C` suffix used elsewhere in OpenDX is conventional C++ source
and is unrelated to these templates.
