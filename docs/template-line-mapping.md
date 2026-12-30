<!-- SPDX-License-Identifier: MIT -->
# Diagnostics for generated libdx sources

Template line mapping is disabled by default. To enable it in a new
out-of-tree build, run these commands from a bootstrapped checkout with
the usual build dependencies installed.

```sh
mkdir build-mapped
cd build-mapped
../configure --enable-template-line-mapping CFLAGS="-O1 -g"
make -j4
make check
```

Keep your other configure options. Omit the flag for a fresh default build
or reconfigure with `--disable-template-line-mapping` to turn it off.
The generated files depend on the configured `local.mk` so switching modes
causes regeneration.

The class generator tracks each included `.X` file separately. Copied C
resumes its original position after class directives. Generated vector
definitions and class queries refer to the class declaration. Method
dispatch and fallback code refer to the method definition directive.

The rendering recipes preserve CPP linemarkers through the intermediate
passes. Use a GCC- or Clang-compatible preprocessor with linemarkers enabled
(avoid `-P`). Expanded statements share the macro invocation location.
A single template line may represent many instructions. A location inside
a macro expansion cannot identify the precise token in the macro definition.

The directives use basenames for reproducible output. For an out-of-tree
build, add the checkout's `src/exec/libdx` directory to your debugger's
source path, for example with GDB's `directory` command. Run gcov where it
can read those templates, or supply the source directory to your coverage
collector. Macros that evaluate `__FILE__` and `__LINE__` during final
compilation can report different values, including in assertion messages.
Coverage and stepping may combine several generated statements on one line.
CodeQL and hosted reporting tools may handle logical filenames differently.

Run the focused tests from the checkout root on Linux with GNU Make,
AWK, binutils and the selected compiler installed.

```sh
CC=gcc python3 tests/generators/test_line_mapping.py -v
CC=clang python3 tests/generators/test_line_mapping.py -v
```

The tests compare generated C and headers in both modes, exercise serial
and parallel generation, and check diagnostics on isolated templates.
Clang can change leading indentation in `quad.c` and `triangle.c`
when linemarkers survive intermediate preprocessing. The comparison
tolerates leading horizontal indentation in those two files only when
there are no continued lines. It retains internal whitespace, token
spellings and directive boundaries and reports a bounded unified diff
for unexpected changes. Mapped output must still be byte-identical
between serial and parallel generation.
The Clang build workflow also compiles and tests OpenDX with mapping enabled.
A small executable checks runtime locations and decoded DWARF line records.
The GCC run also checks gcov attribution.
