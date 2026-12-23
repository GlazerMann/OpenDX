#------------------------------------------------------------------------------
# PURPOSE:  Makefile  -  Builds IBM Data Explorer Wrappers for Python
#------------------------------------------------------------------------------

#
# FIXME - Import these 
#   (actually more of this Wrapper stuff could be pulled out and reused too)
#
CWD      = `pwd`
ARCH     = IRIX
DX_ARCH  = sgi
LINK_SO  = ld -shared -rdata_shared
RPATH    = -rpath
#OPT      = -O -KPIC
OPT      = -g -KPIC

#
# Models3Vis
#
#M3TOOLS         = /project
#VIS             = $(M3TOOLS)/Models3Vis/code/VisualizationSubsystem
#VIS_LIB         = $(VIS)/lib/$(ARCH)
#EXT             = $(M3TOOLS)/Models3Vis/code/External
#EXT_INC         = $(EXT)/include
#EXT_LIB         = $(EXT)/lib/$(ARCH)
##RPATH_DIR       = $(VIS)/lib/$(ARCH)
#RPATH_DIR       = $(CWD)

#
# OpenDX - IBM Data Explorer
#
DXHOME             = $(HOME)/software/dx
DX_ARCHFLAG        = -n32
DX_INC             = $(DXHOME)/dx/include
DX_LIB             = $(DXHOME)/dx/lib_$(DX_ARCH)
DXLINK_LIB_STATIC  = $(DX_LIB)/libDXL.a
DXLINK_LIB_DYNAMIC = $(CWD)/libDXL.so

#
# Commercial DX (n32 wrappers) - IBM Data Explorer
#
#DXHOME             = /software/supported/dx
#DX_ARCHFLAG        = -n32
#DX_INC             = $(DXHOME)/include/dx
#DX_LIB             = $(DXHOME)/lib_sgi.n32
#DXLINK_LIB_STATIC  = $(DX_LIB)/libDXL.a
#DXLINK_LIB_DYNAMIC = $(CWD)/libDXL.so

#
# Commercial DX (o32 wrappers) - IBM Data Explorer  (DON'T USE ANYMORE!)
#
#DXHOME             = /usr/lpp/dx
#DX_ARCHFLAG        = -o32
#DX_INC             = $(DXHOME)/include/dx
#DX_LIB             = $(DXHOME)/lib_$(DX_ARCH)
#DXLINK_LIB_STATIC  = $(DX_LIB)/libDXL.a
#DXLINK_LIB_DYNAMIC = $(CWD)/libDXL.so


#
# Basic Tools
#
BUILD_SO      = $(LINK_SO) $(OPT) $(DX_ARCHFLAG) $(LDFLAGS) $(RPATH) $(RPATH_DIR) -L$(RPATH_DIR)

#
# SWIG
#
SWIG_PYTHON     = swig-1.1 -shadow -python -dnone

#
# Python
#
PYTHON_SHORT_VERS = 1.5
PYTHON_LONG_VERS  = 1.5.2

PYTHON_BASE     = /usr/local
PYTHON_INC      = $(PYTHON_BASE)/include/python$(PYTHON_SHORT_VERS)
PYTHON_ARCH_INC = $(PYTHON_BASE)/include/python$(PYTHON_SHORT_VERS)
PYTHON          = $(PYTHON_BASE)/bin/python
# FIXME: compile shared lib python in Models3Vis
#PYTHON_LIB_DIR  = /usr/local/lib/python$(PYTHON_SHORT_VERS)/config
#PYTHON_LIB      = -lpython
PYTHON_COMPILEALL = $(PYTHON) -OO \
                    $(PYTHON_BASE)/lib/python$(PYTHON_SHORT_VERS)/compileall.py

#
# Other flags
#
MYIFLAGS = -I/usr/include -I$(PYTHON_INC) -I$(PYTHON_ARCH_INC) -I$(DX_INC)
IFLAGS   = $(MYIFLAGS)
CFLAGS   = $(OPT) $(DX_ARCHFLAG) $(IFLAGS) -w
LIBS     = $(DXLINK_LIB_STATIC)

#
# Targets
#   (Were this GNU make, we could eliminate all this redundancy:
#    $WRAPPER_MOD=$(WRAPPER_SPEC:%.i=%.so ;  ...etc...)
#
WRAPPER_SPEC  = DXL.i DXL_typemaps.i DXL_h_munged.i DXL_additions.i
LIBNAMES      = DXL
WRAPPER_MOD   = DXLc.so
WRAPPER_C     = DXL_wrap.c
WRAPPER_O     = DXL_wrap.o
WRAPPER_PY    = DXL.py
WRAPPER_PYO   = DXL.pyo

#
# Build productions
#

all : $(WRAPPER_MOD) $(WRAPPER_PYO) make_links

$(WRAPPER_MOD) : $(WRAPPER_O) $(DXLINK_LIB_STATIC)
	for f in $(LIBNAMES); do \
	  $(BUILD_SO) -o $${f}c.so $${f}_wrap.o $(LIBS); \
	  rm -f so_locations; \
	  done

$(WRAPPER_C) $(WRAPPER_PY) : $(WRAPPER_SPEC)
	for f in $(LIBNAMES); do \
	  $(SWIG_PYTHON) $(IFLAGS) -o $${f}_wrap.c $${f}.i; \
	  done

$(WRAPPER_PYO) : $(WRAPPER_PY)
	$(PYTHON_COMPILEALL) -l $(PWD)

make_links:
#	 for f in $(WRAPPER_MOD); do \
#	   rm -f $(VIS_LIB)/$$f; \
#	   ln $$f $(VIS_LIB)/$$f; \
#	   done

#------------------------------------------------------------------------------
#
# libDXL.a -> libDXL.so
#
#$(DXLINK_LIB_DYNAMIC) : $(DXLINK_LIB_STATIC)
#
#.a.so:
#	 rm -rf TMP
#	 mkdir TMP
#	 cd TMP
#	 ar x $*.a
#	 -chmod 644 _*_ 2> /dev/null
#	 $(BUILD_SO) -o $*.so TMP/*.o $(BASIC_LIBS)
#	 rm -rf TMP
#------------------------------------------------------------------------------

# For clean, don't nuke SWIG-generated wrapper files.  That is, unless 
#   we integrate SWIG into the build too.
clean:
	rm -f $(WRAPPER_MOD)  *.pyc *.pyo *.o so_locations core

# For clobber, nuke everything that can't be regenerated
clobber:
	make clean
	rm -f $(WRAPPER_C) $(WRAPPER_PY)
	rm -f *.so


