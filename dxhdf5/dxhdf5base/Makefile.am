######################################################################
##
## File:	Makefile.am
##
## Purpose:	Template for creating Makefile.in for the dxhdf5base
##		subdirectory.
##
## Version:	$Id: Makefile.am,v 1.4 2006/11/12 10:31:23 ijs Exp $
##
## dxhdf5 Project, University of Colorado
##
######################################################################

# to make sure header files go into a distribution
noinst_HEADERS = Dh.h \
	DhBasicException.h \
	DhDX.h \
	DhDXDebug.h \
	DhDXException.h \
	DhDXGeneral.h \
	DhDXH5PtclField.h \
	DhDXInput.h \
	DhDXPtclField.h \
	DhField.h \
	DhGeneral.h \
	DhGridField.h \
	DhH5.h \
	DhH5FieldFile.h \
	DhH5General.h \
	DhH5Hyperslab.h \
	DhH5PtclFile.h \
	DhH5Slab.h \
	DhHDF5GridField.h \
	DhOpenDX.h

noinst_LTLIBRARIES = libdxhdf5base.la

libdxhdf5base_la_SOURCES = \
	DhBasicException.cpp DhDXDebug.cpp DhDXException.cpp \
	DhDXH5PtclField.cpp DhDXInput.cpp DhDXPtclField.cpp DhField.cpp \
	DhGridField.cpp DhH5FieldFile.cpp DhH5General.cpp DhH5Hyperslab.cpp \
	DhH5PtclFile.cpp DhH5Slab.cpp DhHDF5GridField.cpp

# Let libtool select PIC objects when linking the loadable module.

AM_CPPFLAGS = @HDF5_CPPFLAGS@ @DX_INCDIR@
