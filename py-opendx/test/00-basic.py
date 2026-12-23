#!/usr/bin/env python
#
#  0-basic.py  -  Simple DXLink test that connects and disconnects from the
#                 DX executive
#

import sys, os, DX
from DX.DXL import *

#
# Success test
#
print "\n----- SUCCESS TEST: -----\n"
conn = DXLStartDX( DX.DXEXEC + " -execonly", None )
DXLExitDX( conn )

#
# Failure test: Bad host type
#
print "----- FAILURE TEST -----:\n"
conn = DXLStartDX( "abc -execonly", None )
DXLExitDX( conn )
