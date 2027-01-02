#!/bin/sh
# Run from a configured source tree, with CPPFLAGS pointing to dxconfig.h.
set -eu
compile() {
    "${CC:-cc}" ${CPPFLAGS:-} -Iinclude -x c -fsyntax-only -Wformat -Werror=format -Werror=format-security -
}
probe() {
    printf '%s\n' '#include <dx/dx.h>' "void check(char *text) { $1; }" | compile
}
for call in 'DXSetError(ERROR_INTERNAL, ' 'DXAddMessage(' 'DXWarning(' 'DXMessage(' 'DXUIMessage("UI", ' 'DXDebug("D", '; do
    probe "${call}\"%s\", text)"
    if probe "${call}text)" 2>/dev/null; then
        echo "missing format-security diagnostic for ${call}" >&2
        exit 1
    fi
    if probe "${call}\"%d\", text)" 2>/dev/null; then
        echo "missing argument type diagnostic for ${call}" >&2
        exit 1
    fi
done
