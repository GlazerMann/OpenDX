#!/usr/bin/env python
#
#  12-userctl3.py  - Give the user control of DX rendering in a DX window
#                    via mouse translations.
#
#                    This is basically the same as 09-userctl2.py, but here
#                    we provide a switch (NET_INLINE) to either load the
#                    network from disk or create it on-the-fly using
#                    DXLSend directives.
#
#  NOTE:  For reasons we don't yet understand, you must encase the
#         the DXLSend-created visual program inside a macro in order for the
#         software-rendering interactors to work.  The hardware interactors
#         work regardless -- go figure!
#
  
import sys, os, socket, string, DX
from DX.DXL  import *
from Tkinter import *

IMAGE_WIDTH      = 640
IMAGE_HEIGHT     = 480
HW_RENDER_MODE   = "opengl"                # "none", "gl", "opengl" 
#HW_RENDER_MODE   = "none"                # "none", "gl", "opengl" 
HW_RENDER_APPROX = "none"                 # "none", "box", "dots", "wireframe"
NET_INLINE       = 1

#-----------------------------------------------------------------------------

def InitDX( depth, hw_render_mode ):
  """  Initializes and returns a connection to the DX executive.

       INPUT   : hw_render_mode - "none", "gl", "opengl"
                 depth          - 8 or 24; depth of windows to display in
       RETURNS : conn           - an open DX connection

  """

  assert hw_render_mode in [ "none", "gl","opengl" ]

  os.putenv( "DXNO_BACKING_STORE", "1" );     # Make any difference??
  os.putenv( "DXFLING"           , "1" );     # Rotate after release
  
  cmd = DX.DXEXEC + " -execonly"
  if hw_render_mode != "none": cmd = cmd + " -hwrender %s" % hw_render_mode
  if depth          == 8     : cmd = cmd + " -8bitcmap private"
  conn = DXLStartDX( cmd, None )
#  DXLSetMessageDebugging( conn, 1 )

  return conn

#-----------------------------------------------------------------------------

def test():

  depth = 0

  # Parse arguments

  if len( sys.argv ) > 1:
    try:    depth = int( sys.argv[2] )
    except: depth = 0
    if depth not in [ 8, 24 ] or sys.argv[1] != "-depth":
      print "FORMAT: %s [-depth 8|24]\n" % sys.argv[0]
      sys.exit(0)
     
  # Determine the depth, if non specified
  root     = Tk()
  root.wm_withdraw()

  if not depth: depth = root.winfo_depth()

  if depth == 8: visual = "pseudocolor 8"
  else:          visual = "truecolor  24"

  # Create the GUI
  main     = Toplevel( root, visual=visual )
  frame    = Frame( main, visual=visual, 
                    width = IMAGE_WIDTH, height = IMAGE_HEIGHT )
  frame.pack_propagate( 0 )

  picture  = Frame( frame, background="", colormap="new" )
  button   = Button( main, text="Quit", command = root.quit )

  # FIXME:  Need to tell DX to resize when we resize
  picture.pack( expand=Y, fill=BOTH )
  frame.pack( expand=Y, fill=BOTH )
  button.pack()

  main.update_idletasks()

  # Display config
  localhost   = socket.gethostname()
  displayhost = string.split( root.winfo_screen(), ':' )[0]
  if not displayhost or displayhost == "unix":
    displayhost = localhost

  print "\nPYTHON-DX SUPERVISE INTERACTOR DEMO"
  print   "___________________________________\n"
  print "CONFIGURATION:"
  print "  Local Machine          : %s" % localhost
  print "  Display                : %s" % displayhost
  print "  Hardware Acceleration  : %s" % HW_RENDER_MODE
  print "  Rendering Approximation: %s" % HW_RENDER_APPROX

  # Create a DX connection displaying a color cube in our Tk widget's X window
  conn  = InitDX( depth, HW_RENDER_MODE )

  if NET_INLINE:

    exDXLBeginMacroDefinition( conn, 'macro main()' )

    DXLSend( conn, 'ds  = Import( "/usr/lpp/dx/samples/data/watermolecule" );' )
    DXLSend( conn, 'iso = Isosurface( ds, value = 0.31 );' )
    DXLSend( conn, 'camera = AutoCamera( iso );' )
    DXLSend( conn, ('where, size, events = SuperviseWindow( "Test", ' +
             'parent = %s );') %
             ( picture.winfo_id() ) )

    DXLSend( conn, 'object, camera2, where2, events2 = SuperviseState( '
             'where = where, '+
             'defaultCamera = camera, object = iso, size = size, ' +
             'events = events, mode = 0 );' )
                 # MODES = { -1:None, 0:Rotate, 1:Pan, 2:Zoom }

    if HW_RENDER_MODE == "none": mode = "software"
    else:                        mode = "hardware"

    DXLSend( conn,
             'object2 = Options( object, "rendering mode", "%s" );' % mode )

    DXLSend( conn, 'Display( object2, camera2, where=where2 );' )
    exDXLEndMacroDefinition( conn )

  else:

    DXLLoadVisualProgram( conn, '12-userctl3.net' )
    DXLSetInteger( conn, "svwin_parent", picture.winfo_id() )

  exDXLExecuteOnChangeNamed( conn, 'main' )
  
  root.mainloop()

  DXLExitDX( conn )

if __name__ == "__main__":
  test()
