#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
root=$(cd "${1:?Usage: $0 /path/to/installed/dx}" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
cp "$root/samples/program_guide/hello.c" .
cat > check.c <<'C'
#include <dx/dx.h>
#include <string.h>
extern Error m_Hello(Object *, Object *);
int main(void)
{
    Object in[1], out[1] = {NULL};
    char *value = NULL;
    DXInitModules();
    in[0] = (Object)DXNewString("sample");
    if (!in[0] || !m_Hello(in, out) ||
        !DXExtractString(out[0], &value) || strcmp(value, "hello sample") != 0)
        return 1;
    DXDelete(in[0]);
    DXDelete(out[0]);
    return 0;
}
C
cat > Makefile <<'MAKE'
include $(BASE)/lib_linux/arch.mak
check: check.c hello.c
	$(DXCC) $(DXCFLAGS) -I$(BASE)/include $(DXLDFLAGS) -o $@ $^ -L$(BASE)/lib_linux -lDXcallm -lDXlite $(DXEXECLINKLIBS)
MAKE
make BASE="$root"
export DXROOT="$root" DXEXECROOT="$root"
export LD_LIBRARY_PATH="$root/lib_linux${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
timeout 60s ./check
