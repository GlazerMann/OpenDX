# This file was created automatically by SWIG.
import DXLc


#-------------- FUNCTION WRAPPERS ------------------

DXLStartDX = DXLc.DXLStartDX

DXLCloseConnection = DXLc.DXLCloseConnection

DXL_C_SetSynchronization = DXLc.DXL_C_SetSynchronization

DXLConnectToRunningServer = DXLc.DXLConnectToRunningServer

DXLSetMessageDebugging = DXLc.DXLSetMessageDebugging

DXLGetSocket = DXLc.DXLGetSocket

DXLIsMessagePending = DXLc.DXLIsMessagePending

DXLHandlePendingMessages = DXLc.DXLHandlePendingMessages

DXL_C_SetBrokenConnectionCallback = DXLc.DXL_C_SetBrokenConnectionCallback

DXL_C_SetErrorHandler = DXLc.DXL_C_SetErrorHandler

DXL_C_SetMessageHandler = DXLc.DXL_C_SetMessageHandler

DXL_C_RemoveMessageHandler = DXLc.DXL_C_RemoveMessageHandler

DXL_C_SetValueHandler = DXLc.DXL_C_SetValueHandler

DXL_C_RemoveValueHandler = DXLc.DXL_C_RemoveValueHandler

DXLSetValue = DXLc.DXLSetValue

DXLSetInteger = DXLc.DXLSetInteger

DXLSetScalar = DXLc.DXLSetScalar

DXLSetString = DXLc.DXLSetString

DXLLoadVisualProgram = DXLc.DXLLoadVisualProgram

DXLLoadMacroFile = DXLc.DXLLoadMacroFile

DXLLoadMacroDirectory = DXLc.DXLLoadMacroDirectory

exDXLLoadScript = DXLc.exDXLLoadScript

exDXLBeginMacroDefinition = DXLc.exDXLBeginMacroDefinition

exDXLEndMacroDefinition = DXLc.exDXLEndMacroDefinition

uiDXLLoadConfig = DXLc.uiDXLLoadConfig

uiDXLSyncExecutive = DXLc.uiDXLSyncExecutive

uiDXLOpenVPE = DXLc.uiDXLOpenVPE

uiDXLCloseVPE = DXLc.uiDXLCloseVPE

uiDXLOpenSequencer = DXLc.uiDXLOpenSequencer

uiDXLCloseSequencer = DXLc.uiDXLCloseSequencer

uiDXLOpenAllImages = DXLc.uiDXLOpenAllImages

uiDXLCloseAllImages = DXLc.uiDXLCloseAllImages

DXLQuery = DXLc.DXLQuery

uiDXLConnectToRunningServer = DXLc.uiDXLConnectToRunningServer

uiDXLStartServer = DXLc.uiDXLStartServer

uiDXLDisconnect = DXLc.uiDXLDisconnect

uiDXLSaveVisualProgram = DXLc.uiDXLSaveVisualProgram

uiDXLOpenImageByLabel = DXLc.uiDXLOpenImageByLabel

uiDXLOpenImageByTitle = DXLc.uiDXLOpenImageByTitle

uiDXLCloseImageByLabel = DXLc.uiDXLCloseImageByLabel

uiDXLCloseImageByTitle = DXLc.uiDXLCloseImageByTitle

uiDXLOpenAllColorMapEditors = DXLc.uiDXLOpenAllColorMapEditors

uiDXLOpenColorMapEditorByLabel = DXLc.uiDXLOpenColorMapEditorByLabel

uiDXLOpenColorMapEditorByTitle = DXLc.uiDXLOpenColorMapEditorByTitle

uiDXLCloseAllColorMapEditors = DXLc.uiDXLCloseAllColorMapEditors

uiDXLCloseColorMapEditorByLabel = DXLc.uiDXLCloseColorMapEditorByLabel

uiDXLCloseColorMapEditorByTitle = DXLc.uiDXLCloseColorMapEditorByTitle

uiDXLResetServer = DXLc.uiDXLResetServer

DXLSync = DXLc.DXLSync

uiDXLSetRenderMode = DXLc.uiDXLSetRenderMode

DXL_C_GetExecutionStatus = DXLc.DXL_C_GetExecutionStatus

DXLExecuteOnce = DXLc.DXLExecuteOnce

DXLExecuteOnChange = DXLc.DXLExecuteOnChange

exDXLExecuteOnceNamed = DXLc.exDXLExecuteOnceNamed

exDXLExecuteOnceNamedWithArgsV = DXLc.exDXLExecuteOnceNamedWithArgsV

exDXLExecuteOnChangeNamed = DXLc.exDXLExecuteOnChangeNamed

exDXLExecuteOnChangeNamedWithArgsV = DXLc.exDXLExecuteOnChangeNamedWithArgsV

DXLEndExecution = DXLc.DXLEndExecution

DXLEndExecuteOnChange = DXLc.DXLEndExecuteOnChange

DXLSequencerCtl = DXLc.DXLSequencerCtl

DXLExitDX = DXLc.DXLExitDX

DXLSend = DXLc.DXLSend

DXError = DXLc.DXError

WaitForDXIdle = DXLc.WaitForDXIdle

DXLSetSynchronization = DXLc.DXLSetSynchronization

DXLGetExecutionStatus = DXLc.DXLGetExecutionStatus

DXLSetErrorHandler = DXLc.DXLSetErrorHandler

DXLSetMessageHandler = DXLc.DXLSetMessageHandler

DXLRemoveMessageHandler = DXLc.DXLRemoveMessageHandler

DXLSetValueHandler = DXLc.DXLSetValueHandler

DXLRemoveValueHandler = DXLc.DXLRemoveValueHandler

DXLSetBrokenConnectionCallback = DXLc.DXLSetBrokenConnectionCallback



#-------------- VARIABLE WRAPPERS ------------------

DXL_ERROR = DXLc.DXL_ERROR
DXL_OK = DXLc.DXL_OK
PACK_INTERRUPT = DXLc.PACK_INTERRUPT
PACK_MACRODEF = DXLc.PACK_MACRODEF
PACK_FOREGROUND = DXLc.PACK_FOREGROUND
PACK_BACKGROUND = DXLc.PACK_BACKGROUND
PACK_ERROR = DXLc.PACK_ERROR
PACK_MESSAGE = DXLc.PACK_MESSAGE
PACK_INFO = DXLc.PACK_INFO
PACK_LINQUIRY = DXLc.PACK_LINQUIRY
PACK_LRESPONSE = DXLc.PACK_LRESPONSE
PACK_COMPLETE = DXLc.PACK_COMPLETE
PACK_LINK = DXLc.PACK_LINK
SeqPlayForward = DXLc.SeqPlayForward
SeqPlayBackward = DXLc.SeqPlayBackward
SeqPause = DXLc.SeqPause
SeqStep = DXLc.SeqStep
SeqStop = DXLc.SeqStop
SeqPalindromeOn = DXLc.SeqPalindromeOn
SeqPalindromeOff = DXLc.SeqPalindromeOff
SeqLoopOn = DXLc.SeqLoopOn
SeqLoopOff = DXLc.SeqLoopOff
DXL_PACKETTYPE_LAST = DXLc.DXL_PACKETTYPE_LAST
