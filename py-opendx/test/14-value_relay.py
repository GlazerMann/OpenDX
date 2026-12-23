#!/usr/bin/env python3
#
#  14-value_relay.py  -  Relay values into and out of a network like
#                        interactors do.  This is leading up to
#                        implementing our own DXUI.
#

import sys, os, time, DX
from DX.DXL import *

dxl_value = 0

def DXValueHandler( conn, name, value ):
  global dxl_value
  print("DX: %s is %s" % ( name, value ))
  dxl_value = int( value )

def CreateNet( conn ):
  exDXLBeginMacroDefinition( conn, 'macro main()' )
  DXLSend( conn, "DXLOutput( \"value\", somevalue );" )
  exDXLEndMacroDefinition( conn )
  DXLSend( conn, "somevalue = %d;" % 0 )
  print("--> Setting new value to %d" % 0)
  DXLSetValueHandler( conn, "value", DXValueHandler )

def IncrementValue( conn ):
  WaitForDXIdle  ( conn )
  print("--> Setting new value to %d" % (dxl_value+1))
  DXLSend( conn, "somevalue = %d;" % (dxl_value+1) )


if __name__ == "__main__":
  conn = DXLStartDX( DX.DXEXEC + " -execonly", None )
  CreateNet( conn )
  DXLExecuteOnce( conn )

  for i in range(10):
    IncrementValue( conn )
    DXLExecuteOnce( conn )

  WaitForDXIdle  ( conn )
  DXLRemoveValueHandler( conn, "value" )
  DXLExitDX      ( conn )
