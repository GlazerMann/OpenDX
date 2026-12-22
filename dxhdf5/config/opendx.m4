dnl ######################################################################
dnl
dnl File: acinclude.m4
dnl
dnl Purpose: this file defines OpenDX macros which dxhdf5 uses
dnl
dnl Version: $Id: opendx.m4,v 1.6 2006/11/12 22:28:10 ijs Exp $
dnl
dnl ######################################################################

dnl ######################################################################
dnl
dnl Finds OpenDX
dnl
dnl ######################################################################

AC_DEFUN([OPENDX_CHECK],
[
AC_ARG_VAR(DXROOT, [points to the OpenDX directory])
AC_ARG_VAR(DXARCH, [architecture name reported by dx -whicharch])
AC_ARG_VAR(DXEXEC, [path to the OpenDX launcher])
AC_ARG_WITH(dxroot,
            [--with-dxroot=<location of OpenDX installation>],
            [DXROOT=$withval])

dnl Skip finding DXROOT if the user provided it.
if test -z "$DXROOT"; then
  _DXROOT_FIND
fi

if test -n "$DXROOT" && test -z "$DXEXEC"; then
  DXEXEC="$DXROOT/bin/dx"
fi
_DXARCH_FIND


AC_ARG_WITH(dx-incdir,
            [--with-dx-incdir=<location of OpenDX includes>],
            [DX_INCDIR=$withval])

AC_ARG_WITH(dx-libdir,
            [--with-dx-libdir=<location of OpenDX library>],
            [DX_LIBDIR=$withval])


dnl If we know DXROOT, then we can know DX_INCDIR.
dnl We don't overwrite DX_INCDIR.
if test -n "${DXROOT}" -a -z "${DX_INCDIR}"; then
	DX_INCDIR="${DXROOT}/include";
fi

dnl If we know DXROOT and DXARCH, then we can know DX_LIBDIR.
dnl We don't overwrite DX_LIBDIR.
if test -n "${DXROOT}" -a -n "${DXARCH}" -a -z "${DX_LIBDIR}"; then
	DX_LIBDIR="${DXROOT}/lib_${DXARCH}"
fi

dnl Add "-I" to DX_INCDIR.
if test -n "${DX_INCDIR}"; then
	DX_INCDIR="-I${DX_INCDIR}"
fi

dnl Add "-L" to DX_LIBDIR.
if test -n "${DX_LIBDIR}"; then
	DX_LIBDIR="-L${DX_LIBDIR}"
fi

dnl If we know DXROOT, but we don't know DXEXEC, then we can
dnl figure out DXEXEC.
if test -n "${DXROOT}" -a -z "${DXEXEC}"; then
	DXEXEC="${DXROOT}/bin/dx";
fi

dnl Exit with error if DXEXEC wasn't found.
if test -z "${DXEXEC}"; then
	AC_MSG_ERROR([Can't find the OpenDX executable called 'dx'.  Please put its directory into your PATH variable.])
fi

AC_SUBST([DXROOT])
AC_SUBST([DXEXEC])
AC_SUBST([DXARCH])
AC_SUBST([DX_INCDIR])
AC_SUBST([DX_LIBDIR])
])


dnl ######################################################################
dnl
dnl Finds DXROOT
dnl
dnl DXROOT is a directory with OpenDX.  It must contain the
dnl subdirectory "include" among other subdirectories.
dnl
dnl DON'T USE THIS MACRO IN YOUR configure.in.  USE "OPENDX_CHECK".
dnl
dnl ######################################################################

AC_DEFUN([_DXROOT_FIND],
[
# Here list all possible paths to OpenDX
DX_SEARCH_PATH="/usr/local/bin:/usr/local/dx/bin:/usr/lpp/dx/bin"

# Add the PATH directories if necessary
if test -n "${PATH}"; then
	DX_SEARCH_PATH="${PATH}:${DX_SEARCH_PATH}"
fi

AC_PATH_PROG(DXEXEC, dx, , ${DX_SEARCH_PATH})

if test -n "$DXEXEC" ; then
	DXROOT_TMP=`"$DXEXEC" -whereami | sed -n -e 's/installed in \(..*\)$/\1/p'`

	if test -n "$DXROOT_TMP"; then
		if test -f "${DXROOT_TMP}/dx/include/dx/dx.h"; then
			DXROOT="${DXROOT_TMP}/dx"
		fi

		if test -f "${DXROOT_TMP}/include/dx/dx.h"; then
			DXROOT="${DXROOT_TMP}"
		fi
	fi
fi
])


dnl ######################################################################
dnl
dnl  Architecture as recognized by OpenDX
dnl
dnl DON'T USE THIS MACRO IN YOUR configure.in.  USE "OPENDX_CHECK".
dnl
dnl ######################################################################

AC_DEFUN([_DXARCH_FIND],
[
AC_MSG_CHECKING(architecture type recognized by OpenDX)

if test -z "$DXARCH" && test -n "$DXEXEC" && test "$cross_compiling" != yes; then
  DXARCH=`"$DXEXEC" -whicharch 2>/dev/null` || DXARCH=
fi
if test -z "$DXARCH"; then
	unameS=`uname -s`
	unameM="`uname -m`"
	DXARCH=unknown
        
	if test $unameS = "FreeBSD" ; then
		DXARCH=freebsd
	elif test `echo $unameS | tr A-Z a-z | sed "s/^.*cygwin.*$/yes/"` = "yes" ; then
		DXARCH=cygwin
	elif test $unameS = "Linux" ; then
		DXARCH=linux
	elif test $unameS = "IRIX" || test $unameS = "IRIX64" ; then
		DXARCH=sgi
	elif test $unameS = "AIX" ; then
		DXARCH=ibm6000
	elif test "$unameM" = "alpha" ; then
		DXARCH=alphax
	elif test $unameS = "HP-UX" ; then
		DXARCH=hp700
	elif test $unameS = "SunOS" ; then
		DXARCH=solaris
	elif test $unameS = "Darwin" ; then
		DXARCH=macos
	fi
fi

AC_MSG_RESULT(${DXARCH})
AC_SUBST([DXARCH])

])
