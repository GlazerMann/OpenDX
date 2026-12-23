#!/usr/bin/env python3
#
#  0-basic.py  -  Simple DXLink test that connects and disconnects from the
#                 DX executive
#

import sys, os, DX
from DX.DXL import *

#
# Success test
#
print("\n----- SUCCESS TEST: -----\n")
conn = DXLStartDX( DX.DXEXEC + " -execonly", None )
DXLExitDX( conn )
