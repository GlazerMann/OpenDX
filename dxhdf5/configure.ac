dnl ------------------------------------------------------------------
dnl
dnl File:	configure.in
dnl
dnl Purpose:	configure.in for the dxhdf5 project
dnl
dnl Version:	$Id: configure.in,v 1.42 2006/11/12 12:40:49 ijs Exp $
dnl
dnl dxhdf5 project, University of Colorado
dnl
dnl ------------------------------------------------------------------

AC_INIT([dxhdf5], [0.4.5], [dxhdf5-devel@cips.colorado.edu])
AC_PREREQ([2.69])
AC_CONFIG_AUX_DIR([config])
AC_CONFIG_MACRO_DIR([config])
AC_CONFIG_SRCDIR([./modules/dxhdf5.cpp])
AC_CONFIG_HEADERS([config.h])
AM_INIT_AUTOMAKE([foreign])


dnl ------------------------------------------------------------------
dnl
dnl Do the system checking
dnl
dnl ------------------------------------------------------------------

AC_CANONICAL_HOST
AC_PROG_CC
AC_PROG_CXX
LT_INIT([dlopen])


dnl ------------------------------------------------------------------
dnl
dnl OpenDX
dnl
dnl ------------------------------------------------------------------

OPENDX_CHECK


dnl ------------------------------------------------------------------
dnl
dnl Check if we can link with the OpenDX library
dnl
dnl ------------------------------------------------------------------

OLD_CPPFLAGS="${CPPFLAGS}"
OLD_LIBS="${LIBS}"

CPPFLAGS="$CPPFLAGS ${DX_INCDIR}"
LIBS="${DX_LIBDIR} -lDXlite $LIBS"

AC_LANG([C++])
AC_MSG_CHECKING(if I am able to use OpenDX)
AC_LINK_IFELSE(
[AC_LANG_PROGRAM([[#include <dx/dx.h>]],
[[DXNewArray(TYPE_FLOAT, CATEGORY_REAL, 1, 100);]])],
[AC_MSG_RESULT([yes])],
[AC_MSG_RESULT([no])]
[AC_MSG_ERROR([I am unable to use OpenDX with C++.  Has the OpenDX package been installed along with the development files?  If so, has it been compiled with the same C++ compiler that I am using now?  Please read the README file.])]
)

CPPFLAGS="${OLD_CPPFLAGS}"
LIBS="${OLD_LIBS}"


dnl ------------------------------------------------------------------
dnl
dnl HDF5
dnl
dnl ------------------------------------------------------------------

HDF5_CHECK


dnl ------------------------------------------------------------------
dnl
dnl Check if we can link with the HDF5 library
dnl
dnl ------------------------------------------------------------------

OLD_CPPFLAGS="${CPPFLAGS}"
OLD_LIBS="${LIBS}"

CPPFLAGS="$CPPFLAGS ${HDF5_INCDIR}"
LIBS="${HDF5_LIBDIR} -lhdf5_cpp -lhdf5 $LIBS"

AC_LANG([C++])
AC_MSG_CHECKING(if I am able to use the HDF5 library)
AC_LINK_IFELSE(
[AC_LANG_PROGRAM([[#include <H5Cpp.h>]],
[[H5::Exception::dontPrint();]])],
[AC_MSG_RESULT([yes])],
[AC_MSG_RESULT([no])]
[AC_MSG_ERROR([I am unable to use the HDF5 library with C++.  Has the HDF5 library been installed along with the development files?  If so, has it been compiled with the same C++ compiler that I am using now?  Please read the README file.])]
)

CPPFLAGS="${OLD_CPPFLAGS}"
LIBS="${OLD_LIBS}"


dnl ------------------------------------------------------------------
dnl
dnl AIX specific
dnl
dnl ------------------------------------------------------------------

DXHDF5_AIX


dnl ------------------------------------------------------------------
dnl
dnl Checking where to install dxhdf5
dnl
dnl ------------------------------------------------------------------

DXHDF5_PREFIX


dnl ------------------------------------------------------------------
dnl
dnl Find doxygen for C++ documentation
dnl
dnl ------------------------------------------------------------------

AC_ARG_VAR(DOXYGEN, [points to the doxygen command])
AC_PATH_PROG(DOXYGEN, doxygen, , [${PATH}])

if test -z "$DOXYGEN"; then
  AC_MSG_WARN([cannot find the doxygen utility.  Read the README file.])
fi

AC_SUBST([DOXYGEN])


dnl ------------------------------------------------------------------
dnl
dnl Printing relevant information.
dnl
dnl ------------------------------------------------------------------

AC_MSG_NOTICE([***********************************************])
AC_MSG_NOTICE([*])
AC_MSG_NOTICE([* dxhdf5 will be installed in: ${prefix}])
AC_MSG_NOTICE([*])
AC_MSG_NOTICE([***********************************************])


dnl ------------------------------------------------------------------
dnl
dnl Create output files
dnl
dnl ------------------------------------------------------------------

AC_CONFIG_FILES([
config/Makefile
docs/Makefile
docs/ImportHDF5Field.html
docs/ImportHDF5Species.html
dxhdf5base/Makefile
modules/dxhdf5.mdf.tmp
modules/Makefile
modules/dxhdf5
samples/Makefile
Makefile])
AC_OUTPUT
