#!/usr/bin/env python3

import sys
import DX
from .DXL import *



class DXServer:
  """
  A thin wrapper around DXL to make it easier to use.

  See the test() routine in this module for a full example,
  but here's a brief sample usage:

     dx = DXServer()
     dx.SetDepth( depth )
     dx.SetHWRenderMode( hw_render_mode )
     dx.Open()
     dx.LoadVisualProgram( "mynet.net" )
     dx.ExecuteOnChange()
     dx.WaitForIdle()

     # On app termination
     dx.WaitForIdle()
     dx.Close()
  """

  def __init__( self ):
    ( self.conn, self.depth, self.hw_render_mode ) = ( None, 24, "none" )
    ( self.module_path, self.macro_path, self.mdf_file ) = [None]*3
    self.exec_on_change = 0
    self.command = DX.DXEXEC

  def SetDXCommand( self, command ):
    """  INPUT   : command        - Command which invokes IBM Data Explorer  """

    if self.conn is not None:
      raise DXError("Connection is already open")
    self.command = command

  def SetDepth( self, depth ):
    """  INPUT   : depth          - depth of windows to display in  """

    if self.conn is not None:
      raise DXError("Connection is already open")
    self.depth = depth

  def SetHWRenderMode( self, hw_render_mode ):
    """  INPUT   : hw_render_mode - "none", "gl", "opengl"  """

    if hw_render_mode not in ("none", "gl", "opengl"):
      raise ValueError("Unknown rendering mode")
    if self.conn is not None:
      raise DXError("Connection is already open")
    self.hw_render_mode = hw_render_mode

  def SetModulePath( self, module_path ):
    if self.conn is not None:
      raise DXError("Connection is already open")
    self.module_path = module_path

  def SetMacroPath( self, macro_path ):
    if self.conn is not None:
      raise DXError("Connection is already open")
    self.macro_path = macro_path

  def SetMDFFile( self, mdf_file ):
    if self.conn is not None:
      raise DXError("Connection is already open")
    self.mdf_file = mdf_file

  def Open( self ):
    if self.conn is not None:
      raise DXError("Connection is already open")

    # Build DX invocation command
    cmd = self.command + " -execonly"
    if self.hw_render_mode != "none":
      cmd = cmd + " -hwrender %s" % self.hw_render_mode
    if self.depth == 8 : cmd = cmd + " -8bitcmap private"
    if self.mdf_file   : cmd = cmd + (" -mdf %s" % self.mdf_file)
    if self.module_path: cmd = cmd + (" -modules %s" % self.module_path)
    if self.macro_path : cmd = cmd + (" -macros %s" % self.macro_path)

    # Fire up DX
    #   FIXME:  Allow host specification someday
    self.conn = DXLStartDX( cmd, None )

    try:
      self.SetErrorHandlerOnOff(True)
      self.SetBrokenConnectionHandlerOnOff(True)
    except BaseException:
      self.Close()
      raise

  def Close(self):
    if self.conn is None:
      return
    conn, self.conn = self.conn, None
    self.exec_on_change = 0
    DXLExitDX(conn)

  def __enter__(self):
    self.Open()
    return self

  def __exit__(self, *exc):
    self.Close()

  def SetSynchronizationOnOff( self, enable ):
    """  Convenience wrapper for DXLSetSynchronization.  """

    # This calls a our version of the routine that works, unlike IBMs.
    #   It allows us to get error callbacks right after we commit the error
    DXLSetSynchronization( self.conn, enable )

  def SetMessageDebuggingOnOff( self, enable ):
    """  Convenience wrapper for DXLSetMessageDebugging.  """
    DXLSetMessageDebugging( self.conn, enable )

  def _DXBrokenConnectionHandlerCB( self, conn ):
    """  When enabled, called to handle DXLSetBrokenConnectionHandler()
         callback messages.
         This version just raises an exception.
         Enable error handler invocation via SetErrorHandlerOnOff()

         Override this in superclass if you want another broken connection
         handler.
    """

    raise DXError("DX Connection Broken")

  def _DXErrorHandlerCB( self, conn, msg ):
    """  When enabled, called to handle DXLSetErrorHandler() callback messages.
         This version just prints the error to stdout and raises an exception.
         Enable error handler invocation via SetErrorHandlerOnOff()

         Error events == ERROR messages.  Both should be treated the same.
         When one is received, an exception should be thrown.  Then DX
         should be killed/restarted or just terminated because DX may be
         unresponsive.

         Override this in superclass if you want another error handler.
    """

    # NOTE:  Don't call any DXL routines in here.  If we're here because
    #   of a syntax error, DX is hosed and you could trigger another
    #   syntax error (even if your DXL calls are valid), which would
    #   cause this rtn to be called again.

    if self.error_handler_on:
      print("  <DXErr>       : %s" % msg)

      # FIXME:
      # NOTE: Sadly, some messages sent to the DX error handler aren't
      #       crash-and-burn errors while some are.  This ugliness attempts
      #       to differentiate so we don't nuke the client needslessly.
      # EXAMPLES:
      #   "WARNING:  color map does not fully encompass data"
      if msg[:8] != "WARNING:":
        raise DXError("Server Error: %s" % msg)

  def _DXMessageHandlerCB( self, conn, msg, packet_type ):
    """  When enabled, default handler for received all DXLSetMessageHandler
         messages.
         This version just prints the messages to stdout...almost.

         If you plug in an ErrorHandler, and then you plug in an ERROR
         MessageHandler, it OVERRIDES the ErrorHandler (the ErrorHandler
         never gets called.  We fix this DXL annoyance by transferring all
         ERROR messages over to the error handler for processing.

         Error events == ERROR messages.  Both should be treated the same.
         When one is received, an exception should be thrown.  Then DX
         should be killed/restarted or just terminated because DX may be
         unresponsive.

         Enable message handler invocation via SetMessageHandlerOnOff()

         Override this in superclass if you want another message handler
    """

    msg_to_str_lookup = { PACK_INTERRUPT  : "INTERRUPT ",
                          PACK_MACRODEF   : "MACRODEF  ",
                          PACK_FOREGROUND : "FOREGROUND",
                          PACK_BACKGROUND : "BACKGROUND",
                          PACK_ERROR      : "ERROR     ",
                          PACK_MESSAGE    : "MESSAGE   ",
                          PACK_INFO       : "INFO      ",
                          PACK_LINQUIRY   : "LINQUIRY  ",
                          PACK_LRESPONSE  : "LRESPONSE ",
                          PACK_COMPLETE   : "COMPLETE  ",
                          PACK_LINK       : "LINK      " }

    # Hand off all ERROR events to the error handler.
    if packet_type == PACK_ERROR:
      print("Got Error via Message Handler")
      sys.stdout.flush()
      self._DXErrorHandlerCB( conn, msg )
    else:
      print("<DX Msg> %s:  %s" % ( msg_to_str_lookup[ packet_type ], msg ))
      #global time1
      #try:              t = time.time() - time1
      #except NameError: (t,time1) = (0,time.time())
      #print "%8.2f: <DX Msg> %s:  %s" % \
      #       ( t, msg_to_str_lookup[ packet_type ], msg )

  def SetBrokenConnectionHandlerOnOff( self, enable ):
    if ( enable ): handler = self._DXBrokenConnectionHandlerCB
    else:          handler = None
    DXLSetBrokenConnectionCallback( self.conn, handler );

  def SetErrorHandlerOnOff( self, enable ):

    # Always plug in a callback (in DXL, there is no "unplug" API)
    DXLSetErrorHandler( self.conn, self._DXErrorHandlerCB )
    self.error_handler_on = enable

  def SetMessageHandlerOnOff( self, enable, packet_types = None ):
    """  Used to enable/disable calling _DXErrorHandlerCB for error messages.

         NOTE: On new connections, a default PACK_ERROR handler is plugged in.
               But we can unplug it if we want, or plug something else in
               instead.

         ALSO NOTE:  Because of this, if you plug in an ErrorHandler, and
               then you plug in an ERROR MessageHandler, it OVERRIDES the
               ErrorHandler (the ErrorHandler never gets called.  We
               fix this DXL annoyance by transferring all ERROR
               messages over to the error handler for processing.

         INPUTS:  enable       - whether to enable or disable callbacks
                  packet_types - a list of the packet types to enable/disable
                                 printing messages for (if None, then
                                 enable/disable for all message types)
    """

    err_unplugged = 0

    def BuildCB( self, type ):
      def _( conn, msg, self=self, type=type ):
        self._DXMessageHandlerCB( conn, msg, type )
      return _

    if packet_types == None:
      packet_types = list(range( DXL_PACKETTYPE_LAST+1))

    for i in packet_types:
      if enable:
        DXLSetMessageHandler   ( self.conn, i, None, BuildCB( self, i ) )
      else:
        DXLRemoveMessageHandler( self.conn, i, None )
        if i == PACK_ERROR:
          err_unplugged = 1

    # Make sure after it's all said and done that "some" handler is still
    #   plugged in to handle errors.  This is important!
    if err_unplugged:
      self.SetErrorHandlerOnOff( 1 )

  def _DXFileEventCB( self ):
    """ This callback should be invoked when activity is detected on the file
        descriptor associated with our DX connection.  The client
        determines when it is called.

        If you're familiar with XtAddInput() callbacks in Xt, this routine
        serves the same function.  Essentially when the inner select() of
        the application's main event loop says there is data available on
        the DX socket, call this routine to process it.

        E.g. For Tkinter, this routine can be hooked into the GUI's
        select() in its inner mainloop via createfilehandler().

        DX descriptor data is available when we're called, so process all
        pending DX messages and return.

        FIXME: Look at performance of this routine vs. frequency with which
               it is called and, if needed, consider implementing this in
               C like WaitForDXIdle

        INPUT  : file - a Python file for the DX connection
                 mask - the mask used when registering the file
                        (e.g. Tkinter.READABLE)

    """
    DXLHandlePendingMessages( self.conn );

  def _DXWorkProcCB( self ):
    """ This callback should be invoked periodically to process DX server
        messages queued but not yet delivered.

        Basically when DX receives a message from the server, it parses it,
        stuffs it into a structure, and puts it on an event queue
        (see _dxl_ReadFromSocket).

        In some circumstances, the events are all immediately processed
        (e.g. DXLHandlePendingMessages), invoking user callbacks as needed.
        However, in other scenarios, the events are queued but NOT
        processed (DXLSendPacket, DXLNextPacket, DXLGetPacket,
        DXLPeekPacket).

        Therefore we cannot simply use file descriptor activity on the DX
        socket descriptor as our queue to wake up and
        HandlePendingMessages.  This routine should be called periodically
        to process any 'queued but not processed' messages from the DX
        executive.

        For more details, see the DXL implementation of InitializeXMainLoop
        and HandlePendingMessages.
    """
    DXLHandlePendingMessages( self.conn );

  def GetFileEventCB( self ):
    """ Returns a callable object taking no arguments to be invoked
        when descriptor activity is detected on the DX server socket.

        It cleans out the socket input buffer, parses and dispatches all
        available events, and then returns.

        RETURNS: callable object
    """

    return self._DXFileEventCB

  def GetWorkProcCB( self ):
    """ Returns a callable object taking no arguments to be invoked
        when periodically to dispatch 'queued but not processed' events in
        the DXL client layer.

        It cleans out the socket input buffer, parses and dispatches all
        available events, and then returns.

        RETURNS: callable object
    """

    return self._DXWorkProcCB

  #
  # Pass-through methods
  #
  def Sync( self ): DXLSync( self.conn )
  def WaitForIdle( self ): WaitForDXIdle( self.conn )
  def GetSocket  ( self ): return DXLGetSocket( self.conn )
  def Send  ( self, msg ): DXLSend( self.conn, msg )
  def BeginMacroDefinition( self, mhdr ):
    exDXLBeginMacroDefinition( self.conn, mhdr )
  def EndMacroDefinition( self ):
    exDXLEndMacroDefinition( self.conn )

  def GetExecutionStatus( self ): return DXLGetExecutionStatus( self.conn )
  def ExecuteOnce       ( self ):
    self.exec_on_change = 0
    DXLExecuteOnce    ( self.conn )
  def ExecuteOnChange   ( self ):
    self.exec_on_change = 1
    DXLExecuteOnChange( self.conn )
  def ExecuteOnceNamed    ( self, name ):
    self.exec_on_change = 0
    exDXLExecuteOnceNamed( self.conn, name )
  def ExecuteOnChangeNamed( self, name ):
    self.exec_on_change = 1
    exDXLExecuteOnChangeNamed( self.conn, name )
  def EndExecution      ( self ):
    self.exec_on_change = 0
    DXLEndExecution( self.conn )
  def EndExecuteOnChange( self ):
    self.exec_on_change = 0
    DXLEndExecuteOnChange( self.conn )

  # And a new state query
  def IsExecuteOnChangeActive( self ):
    return self.exec_on_change

  # APIs to set DXLInput and DXLInputNamed values
  #   (see the DXLInput note at bottom of file for why DXLSend is here too)
  def SetValue  ( self, var, value ):
    if not isinstance(value, str):
      raise TypeError("Expected text")
    DXLSetValue  ( self.conn, var, value )
    DXLSend      ( self.conn, '%s = %s;' % (var,value) )
  def SetInteger( self, var, value ):
    DXLSetInteger( self.conn, var, value )
    DXLSend      ( self.conn, '%s = %s;' % (var,value) )
  def SetScalar ( self, var, value ):
    DXLSetScalar ( self.conn, var, value )
    DXLSend      ( self.conn, '%s = %s;' % (var,value) )
  def SetString ( self, var, value ):
    if not isinstance(value, str):
      raise TypeError("Expected text")
    DXLSetString ( self.conn, var, value )
    DXLSend      ( self.conn, '%s = "%s";' % (var,value) )

  def LoadVisualProgram ( self, file ): DXLLoadVisualProgram ( self.conn, file )
  def LoadScript        ( self, file ): exDXLLoadScript( self.conn, file )

  def SequencerCtl( self, action ):
    DXLSequencerCtl( self.conn, action )

  #
  # Callback Registration Pass-through methods -
  #   makes the first argument to the callback this DXServer instance rather
  #   than a DXLConnection.
  #
  def SetValueHandler( self, name, callback ):
    def BuildCB( self, callback ):
      def _( conn, name, value, callback=callback, self=self ):
        callback( self, name, value )
      return _

    DXLSetValueHandler( self.conn, name, BuildCB( self, callback ) )

  def RemoveValueHandler( self, name ):
    DXLRemoveValueHandler( self.conn, name )

  # NOT IMPLEMENTED FOR NOW (no need)
  def ExecuteOnceNamedWithArgs     ( self, name, *args ):
    raise NotImplementedError
  def ExecuteOnceNamedWithArgsV    ( self, name, args ):
    raise NotImplementedError
  def ExecuteOnChangeNamedWithArgs ( self, name, *args ):
    raise NotImplementedError
  def ExecuteOnChangeNamedWithArgsV( self, name, args ):
    raise NotImplementedError

  def Query( self, msg ):
    """ What would the client do with this?  DXL uses DXLQuery internally
        for DXLSync, DXLGetValue, and DXLGetExecutionStatus.
    """
    raise NotImplementedError

  # DXL APIs that shouldn't be exposed directly:
  #
  #  conn = DXLStartDX( cmd, host )
  #  conn = DXLConnectToRunningServer( port, host )
  #  bool = DXLIsMessagePending( conn )
  #  DXLExitDX( conn )
  #  DXLHandlePendingMessages( conn )
  #  DXLWaitForEvent( conn )
  #  DXLInitializeXMainLoop( xt_app_ctx, conn )
  #  DXLUninitializeXMainLoop( conn )
