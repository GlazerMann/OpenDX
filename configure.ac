AC_PREREQ([2.69])
dnl Start of configuration ----
AC_INIT([dx],[4.7.0])

dnl Process this file with autoconf to produce a configure script.
AC_CONFIG_SRCDIR([include/dx/arch.h])
AC_CONFIG_AUX_DIR([.])
AC_CONFIG_HEADERS([include/dxconfig.h])
AM_INIT_AUTOMAKE([foreign])
AM_MAINTAINER_MODE([disable])
AC_CANONICAL_HOST
AC_ARG_VAR([ARCH], [override the OpenDX platform directory name])
# Libtool uses find to assemble static libraries, even on minimal build hosts.
AC_PATH_PROG([DX_FIND], [find])
AC_PATH_PROG([DX_CMP], [cmp])
AC_PATH_PROG([DX_DIFF], [diff])
AS_IF([test -z "$DX_FIND"], [AC_MSG_ERROR([find is required (findutils)])])
AS_IF([test -z "$DX_CMP" || test -z "$DX_DIFF"],
      [AC_MSG_ERROR([cmp and diff are required (diffutils)])])
AC_PROG_CC
AC_PROG_CXX
LT_INIT([disable-shared])
PKG_PROG_PKG_CONFIG

VERSION_STRING="04.7.0000"
MAJOR_VERSION=4
MINOR_VERSION=7
MICRO_VERSION=0
AC_DEFINE(DXD_VERSION_STRING, "04.7.0000", [Version String Number])
AC_DEFINE(DXD_COPYRIGHT_STRING,
  ["Open Visualization Data Explorer\nMore Info at www.research.ibm.com/dx\nand www.opendx.org\nVersion - 4.7.0"],
  [Copyright string placed on splash screen startup.])
AC_DEFINE_UNQUOTED(DXD_VERSION, $MAJOR_VERSION, [Version Number])
AC_DEFINE_UNQUOTED(DXD_RELEASE, $MINOR_VERSION, [Release Number])
AC_DEFINE_UNQUOTED(DXD_MODIFICATION, $MICRO_VERSION, [Modification Number])

AC_SUBST(MAJOR_VERSION)dnl
AC_SUBST(MINOR_VERSION)dnl
AC_SUBST(MICRO_VERSION)dnl

BUILDBASE="$ac_pwd"

AC_SUBST(YACC)
AC_SUBST(SHELL)
AC_SUBST(ARCH)
AC_SUBST(DOT_EXE_EXT)
AC_SUBST(INSTALL_BIN_PROGRAM)
AC_SUBST(INSTALL_BIN_SCRIPT)
AC_SUBST(FMT_LIBS)
AC_SUBST(LIBS)
AC_SUBST(JAVABRANCH)
AC_SUBST(JAVAC)
AC_SUBST(JAR)
AC_SUBST(JAVAH)
AC_SUBST(JINC)
AC_SUBST(DX_JAVA_CLASSPATH)
AC_SUBST(JNI_CFLAGS)
AC_SUBST(BUILDBASE)
AC_SUBST(DXEXEC_EXP)
AC_SUBST(DXEXEC_IMP)
AC_SUBST(DXUI_ALDFLAGS)
AC_SUBST(VERSION_STRING)
AC_SUBST(ANYDX)
AC_SUBST(DXABI)
AC_SUBST(DX_RTL_CFLAGS)
AC_SUBST(DX_RTL_ALDFLAGS)
AC_SUBST(DX_RTL_SYSLIBS)
AC_SUBST(DX_RTL_IMPORTS)
AC_SUBST(DX_RTL_DXENTRY)
AC_SUBST(DX_OUTBOARD_LIBS)
AC_SUBST(DX_X_LINK_LIBS)
AC_SUBST(DX_GL_LINK_LIBS)
AC_SUBST(SHARED_LINK)
AC_SUBST(MKDEP)
AC_SUBST(LOCALMAKE)

dnl First set up all the possible configure command line options
dnl

AC_ARG_ENABLE([system-module],
    [AS_HELP_STRING([--disable-system-module], [disable the System module in restricted builds])],
    [], [enable_system_module=yes])
AS_CASE([$enable_system_module],
    [yes], [],
    [no], [AC_DEFINE([DX_DISABLE_SYSTEM_MODULE], [1], [disable the System module in restricted builds])],
    [AC_MSG_ERROR([--enable-system-module accepts only yes or no])])

dnl For the time being, require a command-line arg to build with SMP 
dnl support on linux platforms
AC_ARG_ENABLE(smp_linux,
	      [  --enable-smp-linux     build exec, libs with SMP-parallel capability for Linux platforms (default is disabled)],
	      [with_smp_linux=$enableval],
	      [with_smp_linux='no'])

dnl Since building the libs for all the formats and DX stuff takes so long
dnl this allows you to disable it while developing/extending dx.
AC_ARG_ENABLE(ddx,
	      [  --enable-ddx            build exec, libs for ddx compatibility (default is disabled)],
	      [with_ddx=$enableval],
	      [with_ddx='no'])

dnl Some users will prefer a set of accelerators much more like that of the native
dnl applications on Windows and the MacOS. Required for some limitations on some
dnl keyboards.
AC_ARG_ENABLE(new-keylayout,
	      [  --enable-new-keylayout  build user interface with different accelerators (default is disabled)],
	      [with_new_keylayout=$enableval],
	      [with_new_keylayout='no'])


dnl Since building the libs for all the formats and DX stuff takes so long
dnl this allows you to disable it while developing/extending dx.
AC_ARG_ENABLE(buildlibdx,
	      [  --enable-buildlibdx     enable building libDX.a (default is yes)],
	      [with_buildlibdx=$enableval],
	      [with_buildlibdx='yes'])

dnl This allows you to disable installing the dx html documentation.
AC_ARG_ENABLE(installhtml,
	      [  --enable-installhtml    enable install of html docs (default is yes)],
	      [with_installhtml=$enableval],
	      [with_installhtml='yes'])

dnl Get configuration of ImageMagick

# Disable support for largefiles
AC_ARG_WITH(largefiles,
              [  --without-largefiles    disable support for large (64 bit) file offsets],
              [with_largefiles=$withval],
              [with_largefiles='yes'])

# Enable HDF.
AC_ARG_WITH(hdf,
	      [  --with-hdf              enable HDF (default is yes)],
	      [with_hdf=$withval],
	      [with_hdf='yes'])

# Enable TIFF.
AC_ARG_WITH(tiff,
	      [  --with-tiff             require TIFF (default: auto)],
	      [with_tiff=$withval],
	      [with_tiff=auto])
AS_CASE([$with_tiff], [yes|no|auto], [],
    [AC_MSG_ERROR([--with-tiff expects yes, no or auto])])

AC_ARG_WITH(magick,
	      [  --with-magick           enable ImageMagick (default is yes)],
	      [with_magick=$withval],
	      [with_magick='yes'])

AC_ARG_WITH(statmagick,
	      [  --with-statmagick       enable Link to Static ImageMagick (default is no)],
	      [with_smagick=$withval],
	      [with_smagick='no'])

# Enable CDF.
AC_ARG_WITH(cdf,
	      [  --with-cdf              enable CDF (default is yes)],
	      [with_cdf=$withval],
	      [with_cdf='yes'])

# Enable NetCDF.
AC_ARG_WITH(netcdf,
	      [  --with-netcdf           require NetCDF (default: auto)],
	      [with_netcdf=$withval],
	      [with_netcdf=auto])
AS_CASE([$with_netcdf], [yes|no|auto], [],
    [AC_MSG_ERROR([--with-netcdf expects yes, no or auto])])

# Enable 64-bit arenas, if supported
AC_ARG_WITH(large-arenas,
              [  --with-large-arenas     enable 64-bit arenas, when available (default is no)],
              [with_large_arenas=$withval],
              [with_large_arenas='no'])

AC_ARG_WITH(javadx,
	      [AS_HELP_STRING([--with-javadx], [enable deprecated JavaDX applets (default: no)])],
	      [with_javadx=$withval],
	      [with_javadx=no])
AS_IF([test "$with_javadx" != no], [
  AC_MSG_WARN([JavaDX is deprecated and may be removed in a future release. Modern browsers cannot run Java applets.])
])

AC_ARG_WITH(jni-path,
	      [  --with-jni-path         java jni include search path (default none)],
	      [with_jni_path=$withval],
	      [with_jni_path=''])
if test "$with_jni_path" = "yes"
then
  with_jni_path=''
fi

AC_ARG_WITH(java40jar-path,
	      [  --with-java40jar-path   set path to Netscape's java40.jar (default none)],
	      [with_java40jar_path=$withval],
	      [with_java40jar_path=''])
if test "$with_java40jar_path" != "yes" && test -z "$with_java40jar_path"
then
  with_java40jar_path=''
fi

AC_ARG_WITH(cosmojar-path,
	      [  --with-cosmojar-path    set path to Cosmo's npcosmop211.jar (default none)],
	      [with_cosmojar_path=$withval],
	      [with_cosmojar_path=''])
if test "$with_cosmojar_path" != "yes" && test -z "$with_cosmojar_path"
then
  with_cosmojar_path=''
fi

# Looking for rsh and path
AC_ARG_WITH(rsh,
        [  --with-rsh=PATH         Specify path to remote shell program ],
        [
                rsh_path=$withval
        ],
        [
if test "$ARCH" = "intelnt" ; then
	rsh_path="rsh"
else
                AC_PATH_PROG(rsh_path, rsh)
fi
        ]
)
AC_DEFINE_UNQUOTED(RSH, "$rsh_path", [Path to the system's remote shell.])

AC_ARG_WITH(bsh,
        [  --with-bsh=PATH         Specify path to system bourne shell program ],
        [
                if test "x$withval" != "$no" ; then
                        bsh_path=$withval
                fi
        ],
        [
                AC_PATH_PROG(bsh_path, sh)
        ]
)
AC_DEFINE_UNQUOTED(BSH, "$bsh_path", [Path to the system's Bourne shell.])

dnl End of command line options configuration

dnl Start DX configuration
# Keep legacy tentative definitions working with compilers defaulting to
# -fno-common; never override an explicitly selected common-symbol policy.
if test "$GCC" = yes; then
    dx_c_common_selected=no
    dx_c_std_selected=no
    for dx_c_arg in $CC $CFLAGS $CPPFLAGS; do
        case "$dx_c_arg" in
            -fcommon|-fno-common) dx_c_common_selected=yes ;;
            -std=*|--std=*|-ansi) dx_c_std_selected=yes ;;
        esac
    done
    if test "$dx_c_common_selected" = no; then
        CFLAGS="$CFLAGS -fcommon"
    fi
    # The C sources predate C23 (which removes old-style declarations).
    if test "$dx_c_std_selected" = no; then
        AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[
#if !defined(__STDC_VERSION__) || __STDC_VERSION__ < 202000L
#error Not C23 or newer
#endif
        ]], [[]])], [
            CFLAGS="$CFLAGS -std=gnu11"
            AC_COMPILE_IFELSE([AC_LANG_PROGRAM([], [])], [],
                [AC_MSG_ERROR([C11 compatibility mode is required; set CFLAGS explicitly])])
        ])
    fi
fi

# OpenDX C++ compatibility mode (begin).
# Keep the existing default for legacy UI sources independently of the installed headers.
# Respect explicit language-standard options and older compiler defaults.
if test "$GXX" = yes; then
    dx_cxx_std_selected=no
    for dx_cxx_arg in $CXX $CXXFLAGS $CPPFLAGS; do
        case "$dx_cxx_arg" in
            -std=*|--std=*|-ansi) dx_cxx_std_selected=yes ;;
        esac
    done
    if test "$dx_cxx_std_selected" = no; then
        AC_LANG_PUSH([C++])
        AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[
#if __cplusplus < 201703L
#error Not C++17 or newer
#endif
        ]], [[]])], [
            CXXFLAGS="$CXXFLAGS -std=gnu++14"
            AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[
#if __cplusplus != 201402L
#error Not C++14
#endif
            ]], [[]])], [],
                [AC_MSG_ERROR([C++14 compatibility mode is required; set CXXFLAGS explicitly])])
            AC_MSG_NOTICE([Using GNU++14 for OpenDX compatibility])
        ])
        AC_LANG_POP([C++])
    fi
fi
# OpenDX C++ compatibility mode (end).
AC_LANG([C++])
AC_CHECK_HEADERS(stdlib.h)
AC_LANG([C])

#
# Check for large file support
#
# Retain --without-largefiles as a compatibility alias for the standard
# Autoconf option. Do not use getconf from the build machine.
if test "$with_largefiles" = no; then
    enable_largefile=no
fi
AC_SYS_LARGEFILE

DX_ARCHITECTURE
DX_ARCH_SPECIFIC

if test "$MKDEP" = "" ; then
    MKDEP='$(CC) -M -MG $(DEFS) $(AM_CPPFLAGS) $(CPPFLAGS) $(CFLAGS)'
fi
	
if test "$ARCH" = "intelnt" || test "$ARCH" = mingw; then
    INSTALL_BIN_PROGRAM="dx"
    INSTALL_BIN_SCRIPT=""
else
    INSTALL_BIN_PROGRAM=""
    INSTALL_BIN_SCRIPT="dx"
fi

AC_PROG_INSTALL

if test -z "$LN_S" ; then
    AC_PROG_LN_S
fi

dnl Checks for programs.
dnl AC_PROG_RANLIB
AC_PROG_CXXCPP
AC_PROG_CPP
AC_ARG_ENABLE([template-line-mapping],
  [AS_HELP_STRING([--enable-template-line-mapping],
    [emit template source locations in generated libdx C and headers (default no)])],
  [AS_CASE([$enableval], [yes|no], [],
    [AC_MSG_ERROR([--enable-template-line-mapping accepts yes or no])])],
  [enable_template_line_mapping=no])
AC_SUBST([DX_TEMPLATE_LINES], [$enable_template_line_mapping])
DOT_EXE_EXT="$EXEEXT"

AS_CASE([$ARCH],
    [mingw], [
        AC_CHECK_HEADERS([winsock2.h windows.h], [],
            [AC_MSG_ERROR([the MinGW Windows SDK headers are required])])
        AC_CHECK_LIB([ws2_32], [WSAStartup], [],
            [AC_MSG_ERROR([the MinGW Winsock library is required])])
    ],
    [intelnt], [AC_CHECK_HEADERS([windows.h])],
    [ac_cv_header_windows_h=no])

# On SGI, detect the ABI we're compiling for (handles all methods that
#   can be used to set the ABI target).
if test "$ARCH" = "sgi" ; then
    AC_MSG_CHECKING(for the target SGI ABI ...)
AC_COMPILE_IFELSE(
  [AC_LANG_PROGRAM([[]], [[
   #if defined(sgi) && _MIPS_SIM == _ABI64
   #else
   xyzz
   #endif
   ]])],
  [AC_MSG_RESULT("-64")
   AC_DEFINE(SGI_ABI, -64, [SGI specific ABI])
  ],
  [ AC_COMPILE_IFELSE(
     [AC_LANG_PROGRAM([[]], [[
      #if defined(sgi) && _MIPS_SIM == _ABIO32
      #else
      xyzz
      #endif
      ]])],
   [AC_MSG_RESULT("-32")
    AC_DEFINE(SGI_ABI,-32)], 
   [AC_MSG_RESULT("-n32")
    AC_DEFINE(SGI_ABI,-n32)
   ])
  ]
)
fi

# For SGI, set DXABI based on SGI_ABI
if test "$ARCH" = "sgi" ; then
    case "$SGI_ABI" in
      -64)  DXABI=" $SGI_ABI -L/usr/lib64";;
      -32)  DXABI=" $SGI_ABI -L/usr/lib";;
      -n32) DXABI=" $SGI_ABI -L/usr/lib32";;
    esac
fi

#
# Enable 64-bit arenas if requested and supported
#
AC_MSG_CHECKING(whether to enable large arenas ...)
if test "$with_large_arenas" != 'no' -a \
   "$ARCH" = "sgi" -a "$SGI_ABI" = "-64"; then
  AC_DEFINE(ENABLE_LARGE_ARENAS, 1, [Define to 1 if you need large arenas on SGI])
  AC_MSG_RESULT("yes")
else
  AC_MSG_RESULT("no")
fi

# Code to enable JAVADX to be built

if test -r C:\ ; then
        DIRSEP=";"
else
        DIRSEP=":"
fi

AC_ARG_WITH([opengl],
    [AS_HELP_STRING([--without-opengl], [build the X11/Motif GUI with software rendering only])],
    [], [with_opengl=yes])
AS_CASE([$with_opengl], [yes|no], [],
    [AC_MSG_ERROR([--with-opengl expects yes or no])])
# The hardware renderer requires X even when OpenGL was requested.
AS_IF([test "$with_x" = no], [with_opengl=no])
AM_CONDITIONAL([WITH_OPENGL], [test "$with_opengl" = yes])
AS_IF([test "$with_opengl" = no], [
    AC_DEFINE([DX_NO_OPENGL], [1], [Build without OpenGL hardware rendering])
])
AM_CONDITIONAL([WITH_X], [test "$with_x" != no])
AS_IF([test "$with_x" = no], [
    AC_DEFINE([DX_HEADLESS], [1], [Build without X11, Motif or GLX])
    with_javadx=no
    AS_IF([test "$ARCH" = mingw], [INSTALL_BIN_PROGRAM=""])
])
dx_javadx_requested=$with_javadx
if test "$with_javadx" != 'no'; then
  failed=0;
  passed=0;
  DX_PROG_JAVAC(passed=`expr $passed + 1`,failed=`expr $failed + 1`)
  DX_PROG_JAR(passed=`expr $passed + 1`,failed=`expr $failed + 1`)
  DX_PROG_JAVAH(passed=`expr $passed + 1`,failed=`expr $failed + 1`)
  DX_PATH_JAVA

dnl The following determines if we have the necessary compilers, etc. then look to
dnl see if we can find the jni headers. First look to see if a configure flag sent
dnl this in. If not, look to see if an environment varaible was set. If not, 
dnl use the javac -verbose code to try and determine where they may be.

  if test $failed -eq 0 ; then
    if test -z "$with_jni_path" ; then
      if test -z "$JNIPATH" ; then
        DX_FIND_JNI(passed=`expr $passed + 1`,failed=`expr $failed + 1`)
      else
        DX_FIND_JNI_WITH_PATH($JNIPATH,passed=`expr $passed + 1`,failed=`expr $failed + 1`)
      fi
    else
      DX_FIND_JNI_WITH_PATH($with_jni_path,passed=`expr $passed + 1`,failed=`expr $failed + 1`)
    fi
  fi

  if test $failed -gt 0; then
    with_javadx='no'
    AC_MSG_WARN(JavaDX will be skipped during compilation due to limitations.)
  else
    with_javadx='yes'
    JAVABRANCH=java
    DX_FIND_JDK_CLASSES
    DX_JAVA_CLASSPATH="$ac_cv_jdk_classes"
    if test -z "$with_java40jar_path" ; then
      if test -z "$JAVA40JAR" ; then
        DX_FIND_DEFAULT_NETSCAPE
      else
        DX_FIND_NETSCAPE($JAVA40JAR)
      fi
    else
      DX_FIND_NETSCAPE($with_java40jar_path)
    fi
    if test -z "$with_cosmojar_path" ; then
      if test -z "$COSMOJAR" ; then
        DX_FIND_DEFAULT_COSMO
      else
        DX_FIND_COSMO($COSMOJAR)
      fi
    else
      DX_FIND_COSMO($with_cosmojar_path)
    fi
    WRL_CLASSPATH="$ac_cv_class_netscape"
    if test -n "$ac_cv_class_cosmo" ; then
      WRL_CLASSPATH="$ac_cv_class_netscape$DIRSEP$ac_cv_class_cosmo"
    fi

dnl Fix up the full CLASSPATH to be used with the JAVA compiles.
    TMP_CLASSPATH=./
    if test ! "$CLASSPATH" = "" ; then
	TMP_CLASSPATH=$CLASSPATH$DIRSEP$TMP_CLASSPATH
    fi
    if test ! "$COSMOJAR" = "" ; then
	TMP_CLASSPATH=$COSMOJAR$DIRSEP$TMP_CLASSPATH
    fi
    if test ! "$WRL_CLASSPATH" = "" ; then
	TMP_CLASSPATH=$WRL_CLASSPATH$DIRSEP$TMP_CLASSPATH
    fi
    if test ! "$DX_JAVA_CLASSPATH" = "" ; then
	TMP_CLASSPATH=$DX_JAVA_CLASSPATH$DIRSEP$TMP_CLASSPATH
    fi
    DX_JAVA_CLASSPATH=$TMP_CLASSPATH
    AC_MSG_NOTICE([ DX_JAVA_CLASSPATH :: $DX_JAVA_CLASSPATH ])
  fi

fi
# end of JAVADX configure

AC_LANG([C])

dnl Checks for header files.
AC_HEADER_DIRENT
AC_HEADER_SYS_WAIT

dnl Checks for typedefs, structures, and compiler characteristics.
AC_TYPE_MODE_T
AC_TYPE_PID_T
AC_TYPE_SIZE_T
AC_STRUCT_TM
AC_CHECK_HEADERS([stdlib.h stddef.h string.h memory.h strings.h inttypes.h stdint.h unistd.h sys/time.h])

if test "$ARCH" = "intelnt" -o "$ARCH" = "cygwin" ; then
    ANYDX=AnyDX.dll
elif test "$ARCH" = "macos" ; then
    ANYDX=libAnyDX.jnilib
else
    ANYDX=libAnyDX.so
fi

dnl AC_LANG([C])

dnl DX_CYGWIN_MOUNTS
DX_SET_RTL_FLAGS
AC_CHECK_LIB(pthread, pthread_getspecific)

dnl Check of X related files and set up include directories

AC_PATH_X
if test "$with_x" = no; then
    AC_CHECK_LIB(m, sqrt)
fi
if test "$with_x" != no; then
# AC_PATH_X uses NONE when X is unavailable. Never pass -INONE/-LNONE
# to the compiler or libtool. A path-free result is also valid.
if test -n "$x_includes" && test "$x_includes" != NONE; then
    CPPFLAGS="$CPPFLAGS -I$x_includes"
fi
if test -n "$x_libraries" && test "$x_libraries" != NONE; then
    LIBS="-L$x_libraries $LIBS"
fi

# Supplement manual paths with pkg-config hints. Keep the link checks below
# for platforms without .pc files and for their HAVE_LIB* definitions.
PKG_CHECK_MODULES([DX_X11], [x11 xt xext xmu], [
    CPPFLAGS="$CPPFLAGS $DX_X11_CFLAGS"
    LIBS="$DX_X11_LIBS $LIBS"
], [:])
AS_IF([test "$with_opengl" = yes], [
    PKG_CHECK_MODULES([DX_GL], [gl glu], [
        CPPFLAGS="$CPPFLAGS $DX_GL_CFLAGS"
        LIBS="$DX_GL_LIBS $LIBS"
    ], [:])
])
AC_CHECK_LIB(ICE, IceConnectionNumber)
AC_CHECK_LIB(SM, SmcSetProperties)
AC_CHECK_LIB(xlibcon, printf)
AC_CHECK_LIB(xlib, XCreateWindow)
AC_CHECK_LIB(xt, XtVaGetValues)
AC_CHECK_LIB(xmstatxt, XtVaGetValues)
AC_CHECK_LIB(xmstatic, XmStringFree)
AC_CHECK_LIB(xm, XmStringFree)
AS_IF([test "$with_opengl" = yes], [
    AC_CHECK_LIB(hclglx, glXGetConfig)
    AC_CHECK_LIB(hclglu, gluBuild2DMipmaps)
    AC_CHECK_LIB(glwstati, glAccum)
])

AC_CHECK_LIB(X11, XCreateGC)
AC_CHECK_LIB(Xt, XtMalloc)
AC_CHECK_LIB(Xext, XextAddDisplay)
AC_CHECK_LIB(Xmu, XmuAddInitializer)
AC_CHECK_LIB(m, sqrt)

DX_PATH_XM
if test "$xm_includes" != "" ; then
    CPPFLAGS="$CPPFLAGS -I$xm_includes"
fi
if test "$xm_libraries" != "" ; then
    LIBS="-L$xm_libraries $LIBS"
fi

AS_IF([test "$with_opengl" = yes], [
    AC_CHECK_LIB(GL, glXGetConfig)
    AC_CHECK_LIB(GLU, gluBuild2DMipmaps)
])

AC_CHECK_LIB(Xp, XpSetImageResolution)
AC_CHECK_LIB(Xm, XmGetDestination)
AC_CHECK_FUNC([_XmMapKeyEvents],
	AC_DEFINE(HAVE_XMMAPKEYEVENTS, 1,
		[Define to 1 if your Motif can use _XmMapKeyEvents]))
AC_CHECK_FUNC([HCLXmInit], AC_DEFINE(HAVE_HCLXMINIT, 1,
	[Define to 1 if Windows has XmInit fnct]))
AC_CHECK_FUNC([HCLXtInit], AC_DEFINE(HAVE_HCLXTINIT, 1,
	[Define to 1 if Windows has XtInit fnct]))

# Report missing prerequisites before building hundreds of objects.
AS_CASE([$ARCH], [linux|macos|freebsd], [
    AC_CHECK_HEADERS([X11/Intrinsic.h Xm/Xm.h], [],
        [AC_MSG_ERROR([missing required header; install X11 and Motif development headers])])
    AS_IF([test "$ac_cv_lib_X11_XCreateGC" != yes ||
           test "$ac_cv_lib_Xt_XtMalloc" != yes ||
           test "$ac_cv_lib_Xmu_XmuAddInitializer" != yes ||
           test "$ac_cv_lib_Xm_XmGetDestination" != yes],
        [AC_MSG_ERROR([X11, Xt, Xmu and Motif development libraries are required; check CPPFLAGS and LDFLAGS])])
    AS_IF([test "$with_opengl" = yes], [
        AC_CHECK_HEADERS([GL/gl.h GL/glu.h GL/glx.h], [],
            [AC_MSG_ERROR([install OpenGL and GLU development headers or configure --without-opengl])])
        AS_IF([test "$ac_cv_lib_GL_glXGetConfig" != yes ||
               test "$ac_cv_lib_GLU_gluBuild2DMipmaps" != yes],
            [AC_MSG_ERROR([OpenGL and GLU development libraries are required; check CPPFLAGS and LDFLAGS or configure --without-opengl])])
    ])
])

fi

dnl want to put the Xmu tests in before here!!
DX_X_LINK_LIBS=""
AS_IF([test "$with_x" != no], [DX_X_LINK_LIBS="$LIBS"])

# Optional GIF decoder for the native help viewer (giflib 5.1 or later).
AC_ARG_WITH([gif], [AS_HELP_STRING([--with-gif], [require giflib 5.1+ (default: auto)])],
    [], [with_gif=auto])
AS_CASE([$with_gif], [yes|no|auto], [],
    [AC_MSG_ERROR([--with-gif expects yes, no or auto])])
dx_have_help_gif=no
AS_IF([test "$with_gif" != no], [
AC_CHECK_HEADERS([gif_lib.h])
AS_IF([test "x$ac_cv_header_gif_lib_h" = xyes], [
    AC_CHECK_LIB([gif], [DGifOpenFileName])
])
AS_IF([test "x$ac_cv_header_gif_lib_h" = xyes &&
       test "x$ac_cv_lib_gif_DGifOpenFileName" = xyes], [
    AC_MSG_CHECKING([whether giflib headers support native help graphics])
    AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[
#include <gif_lib.h>
#if !defined(GIFLIB_MAJOR) || GIFLIB_MAJOR < 5 || (GIFLIB_MAJOR == 5 && GIFLIB_MINOR < 1)
#error giflib 5.1 or later is required
#endif
    ]], [[]])], [dx_have_help_gif=yes], [])
    AC_MSG_RESULT([$dx_have_help_gif])
])
])
AS_IF([test "$with_gif" = yes && test "$dx_have_help_gif" != yes],
    [AC_MSG_ERROR([--with-gif requires usable giflib 5.1 or later])])


if test "$with_x" != no; then
dnl The following is set up to check for the old LessTif libraries
dnl
AC_LINK_IFELSE([AC_LANG_PROGRAM([[
#include <Xm/FormP.h>
]], [[
XmFormConstraintPart *p;
p->att[0].type;
]])],
  [],
  [
    AC_DEFINE_UNQUOTED(OLD_LESSTIF, 1, [Define to 1 if Using old version of lesstif])
    AC_MSG_NOTICE([using old version of  LESSTIF])
])

if test "$ARCH" = "solaris" ; then
    OLDLIBS=$LIBS
    LIBS="-L/usr/openwin/lib $LIBS"
    AC_CHECK_LIB(dga, dga_draw_devfd, 
    [
      LIBS="$LIBS -ldga"
      AC_CHECK_LIB(Xmu, XmuAddInitializer, LIBS="$LIBS -lXmu")
    ], LIBS=$OLDLIBS, -lX11)
fi

fi

dnl A couple libs for cygwin
AC_CHECK_LIB(REXP, regcomp)
DX_CHECK_TGMATH

dnl If buildlibdx off then pass this down to the Makefile
AM_CONDITIONAL(WITH_BUILDLIBDX, test $with_buildlibdx = 'yes') 
dnl If install html off then pass this to its Makefile
AM_CONDITIONAL(WITH_INSTALLHTML, test $with_installhtml = 'yes') 

dnl Check for ImageMagick Libraries

dnl Checks for libraries.
AC_CHECK_LIB(g++, main)
AC_CHECK_LIB(dl, main)

dnl Set the CXXFLAG for new keylayout
if test "$with_new_keylayout" != 'no'
then
    AC_DEFINE_UNQUOTED(DX_NEW_KEYLAYOUT, 1, 
	[Define to 1 if you want the new accelerator keys.])
fi

dnl Leave the TIFF check for now incase we want to rewrite the ReadImage
dnl module to use these routines at a later date. 

#
# Check for TIFF
#
have_tiff='no'
LIB_TIFF=''
if test "$with_tiff" != 'no'
then
    PKG_CHECK_MODULES([TIFF], [libtiff-4], [],
        [TIFF_CFLAGS=; TIFF_LIBS="-ltiff -lm"])
    tiff_save_CPPFLAGS="$CPPFLAGS"
    tiff_save_LIBS="$LIBS"
    CPPFLAGS="$CPPFLAGS $TIFF_CFLAGS"
    LIBS="$TIFF_LIBS $LIBS"
    AC_MSG_CHECKING([whether TIFF headers and libraries work together])
    AC_LINK_IFELSE([AC_LANG_PROGRAM([[#include <tiffio.h>]],
        [[TIFF *image = TIFFOpen("test", "r"); if (image) TIFFClose(image);]])], [
        AC_MSG_RESULT([yes])
        LIB_TIFF="$TIFF_LIBS"
        FMT_LIBS="$FMT_LIBS libtiff.a"
        AC_DEFINE([HAVE_LIBTIFF], [1], [Define to 1 if you have the TIFF libraries])
        have_tiff=yes
    ], [
        AC_MSG_RESULT([no])
        CPPFLAGS="$tiff_save_CPPFLAGS"
        LIBS="$tiff_save_LIBS"
        AS_IF([test "$with_tiff" = yes],
            [AC_MSG_ERROR([--with-tiff requires usable TIFF headers and libraries])])
    ])
fi

#
# Check for Xpm
#
have_xpm='no'
LIB_XPM=''
if test "$with_x" != no; then
AS_MESSAGE([checking for XPM support ......])
failed=0;
passed=0;
AC_CHECK_HEADERS(xpm.h X11/xpm.h)
if test "$ac_cv_header_xpm_h" = 'yes' -o "$ac_cv_header_X11_xpm_h" = 'yes'
then
    passed=`expr $passed + 1`
else
    failed=`expr $failed + 1`
fi
AC_CHECK_LIB(Xpm,XpmReadFileToPixmap,passed=`expr $passed + 1`,failed=`expr $failed + 1`, )
AC_MSG_CHECKING(if XPM package is complete)
if test $passed -gt 0
then
    if test $failed -gt 0
    then
	AC_MSG_RESULT(no -- some components failed test)
	have_xpm='no (failed tests)'
    else
	LIB_XPM='-lXpm'
	LIBS="$LIB_XPM $LIBS"
	AC_DEFINE(HAVE_LIBXPM, 1, [Define to 1 if you have the xpm libraries])
	AC_MSG_RESULT(yes)
	have_xpm='yes'
    fi
else
AC_MSG_RESULT(no)
fi


fi

#
# Check for HDF
#
have_hdf='no'
LIB_HDF=''
if test "$with_hdf" != 'no'
then
    AS_MESSAGE([checking for HDF components ......])
    failed=0;
    passed=0;
    AC_CHECK_HEADERS(dfsd.h hdf/dfsd.h)
    if test "$ac_cv_header_dfsd_h" = 'yes' -o "$ac_cv_header_hdf_dfsd_h" = 'yes'
    then
    	passed=`expr $passed + 1`
    else
    	failed=`expr $failed + 1`
    fi
if test "$ARCH" = "intelnt" ; then
    AC_CHECK_LIB(hd421m,Hopen,passed=`expr $passed + 1`,failed=`expr $failed + 1`,[ hm421m.lib ])
    AC_MSG_CHECKING(if HDF package is complete)
    if test $passed -gt 0
    then
    if test $failed -gt 0
    then
	AC_MSG_RESULT(no -- some components failed test)
        have_hdf='no (failed tests)'
    else
	LIB_HDF='-lhm421m'
	LIBS="$LIB_HDF $LIBS"
	FMT_LIBS="$FMT_LIBS hm421m.lib"
	AC_DEFINE(HAVE_LIBDF, 1, [Define to 1 if you have the HDF libraries])
	AC_MSG_RESULT(yes)
	have_hdf='yes'
    fi
    else
    AC_MSG_RESULT(no)
    fi
dnl -- check for unix
else
    AC_CHECK_LIB(df,Hopen,passed=`expr $passed + 1`,failed=`expr $failed + 1`,[ -lz -ljpeg ])
    AC_MSG_CHECKING(if HDF package is complete)
    if test $passed -gt 0
    then
    if test $failed -gt 0
    then
	AC_MSG_RESULT(no -- some components failed test)
        have_hdf='no (failed tests)'
    else
	LIB_HDF='-ldf'
	LIBS="$LIB_HDF $LIBS"
	FMT_LIBS="$FMT_LIBS libdf.a"
	AC_DEFINE(HAVE_LIBDF, 1, [Define to 1 if you have the HDF libraries])
	AC_MSG_RESULT(yes)
	have_hdf='yes'
    fi
    else
    AC_MSG_RESULT(no)
    fi
fi
fi


#
# Check for CDF
#
have_cdf='no'
LIB_CDF=''
if test "$with_cdf" != 'no'
then
    AS_MESSAGE([checking for CDF support ......])
    failed=0;
    passed=0;
    AC_CHECK_HEADER(cdf.h,passed=`expr $passed + 1`,failed=`expr $failed + 1`)
if test "$ARCH" = "intelnt" ; then
    AC_CHECK_LIB(dllcdf,Hopen,passed=`expr $passed + 1`,failed=`expr $failed + 1`,)
    AC_MSG_CHECKING(if CDF package is complete)
    if test $passed -gt 0
    then
    if test $failed -gt 0
    then
	AC_MSG_RESULT(no -- some components failed test)
        have_cdf='no (failed tests)'
    else
	LIB_HDF='-ldllcdf'
	LIBS="$LIB_HDF $LIBS"
	FMT_LIBS="$FMT_LIBS dllcdf.lib"
	AC_DEFINE(HAVE_LIBCDF, 1, [Define to 1 if you have the CDF libraries])
	AC_MSG_RESULT(yes)
	have_cdf='yes'
    fi
    else
    AC_MSG_RESULT(no)
    fi
dnl -- check for unix
else
    AC_CHECK_LIB(cdf,CDFlib,passed=`expr $passed + 1`,failed=`expr $failed + 1`,)
    AC_MSG_CHECKING(if CDF package is complete)
    if test $passed -gt 0
    then
    if test $failed -gt 0
    then
	AC_MSG_RESULT(no -- some components failed test)
        have_cdf='no (failed tests)'
    else
	LIB_CDF='-lcdf'
	LIBS="$LIB_CDF $LIBS"
	FMT_LIBS="$FMT_LIBS libcdf.a"
	AC_DEFINE(HAVE_LIBCDF, 1, [Define to 1 if you have the CDF libraries])
	AC_MSG_RESULT(yes)
        have_cdf='yes'
    fi
    else
        AC_MSG_RESULT(no)
    fi
fi
fi


#
# Check for NETCDF
#
have_netcdf='no'
LIB_NETCDF=''
if test "$with_netcdf" != 'no'
then
    PKG_CHECK_MODULES([NETCDF], [netcdf], [],
        [NETCDF_CFLAGS=; NETCDF_LIBS=-lnetcdf])
    netcdf_save_CPPFLAGS="$CPPFLAGS"
    netcdf_save_LIBS="$LIBS"
    CPPFLAGS="$CPPFLAGS $NETCDF_CFLAGS"
    LIBS="$NETCDF_LIBS $LIBS"
    AC_MSG_CHECKING([whether NetCDF headers and libraries work together])
    AC_LINK_IFELSE([AC_LANG_PROGRAM([[#include <netcdf.h>]],
        [[return nc_copy_att(0, 0, "test", 0, 0);]])], [
        AC_MSG_RESULT([yes])
        LIB_NETCDF="$NETCDF_LIBS"
        FMT_LIBS="$FMT_LIBS libnetcdf.a"
        AC_DEFINE([HAVE_LIBNETCDF], [1], [Define to 1 if you have the NetCDF libraries])
        have_netcdf=yes
    ], [
        AC_MSG_RESULT([no])
        CPPFLAGS="$netcdf_save_CPPFLAGS"
        LIBS="$netcdf_save_LIBS"
        AS_IF([test "$with_netcdf" = yes],
            [AC_MSG_ERROR([--with-netcdf requires usable NetCDF headers and libraries])])
    ])
fi


#
# Check for IMAGEMAGICK
#
have_magick='no'
LIB_MAGICK=''
if test "$with_magick" != 'no'
then
    AS_MESSAGE([checking for ImageMagick support ......])
    AC_CHECK_PROG(HAVE_MC, MagickCore-config, yes, no)

    magick_save_CPPFLAGS="$CPPFLAGS"
    magick_save_LIBS="$LIBS"
    magick_config=''
    magick_archive=''
    if test "$ARCH" != "intelnt"; then
        if test -n "$PKG_CONFIG" &&
             "$PKG_CONFIG" --exists MagickCore &&
             magick_cppflags=`"$PKG_CONFIG" --cflags MagickCore` &&
             magick_libs=`"$PKG_CONFIG" --libs MagickCore`; then
            magick_config=pkg-config
            magick_ldflags=''
            magick_archive=libMagickCore.a
        elif test "$HAVE_MC" = "yes" && test "$cross_compiling" = no &&
             magick_cppflags=`MagickCore-config --cppflags` &&
             magick_ldflags=`MagickCore-config --ldflags` &&
             magick_libs=`MagickCore-config --libs`; then
            magick_config=MagickCore-config
            magick_archive=libMagickCore.a
        elif test "$cross_compiling" = no && command -v Magick-config >/dev/null 2>&1 &&
             magick_cppflags=`Magick-config --cppflags` &&
             magick_ldflags=`Magick-config --ldflags` &&
             magick_libs=`Magick-config --libs`; then
            magick_config=Magick-config
            magick_archive=libMagick.a
        fi
        if test -n "$magick_config"; then
            CPPFLAGS="$magick_cppflags $CPPFLAGS"
            LIB_MAGICK="$magick_ldflags $magick_libs"
        fi
    fi
    failed=0;
    passed=0;
    AC_CHECK_HEADER([magick/api.h],[passed=`expr $passed + 1`],[failed=`expr $failed + 1`])
if test "$ARCH" = "intelnt" ; then
    AC_CHECK_LIB(CORE_RL_magick_,Hopen,passed=`expr $passed + 1`,failed=`expr $failed + 1`,)
    AC_MSG_CHECKING(if ImageMagick package is complete)
    if test $passed -gt 0
    then
    if test $failed -gt 0
    then
	AC_MSG_RESULT(no -- some components failed test)
        have_magick='no (failed tests)'
    else
	if test "$with_smagick" != 'no'
	then
	    LIB_MAGICK='-lCORE_RL_magick_ -lCORE_RL_bzlib_ -lCORE_RL_coders_ -lCORE_RL_filters_ -lCORE_RL_jbig_ -lCORE_RL_jbig_ -lCORE_RL_jp2_ -lCORE_RL_jpeg_ -lCORE_RL_lcms_ -lCORE_RL_libxml_ -lCORE_RL_png_ -lCORE_RL_tiff_ -lCORE_RL_ttf_ -lCORE_RL_wand_ -lCORE_RL_wmf_ -lCORE_RL_zlib_'
	else
	    LIB_MAGICK='-lCORE_RL_magick_'
	fi
	LIBS="$LIB_MAGICK $LIBS"
	FMT_LIBS="$FMT_LIBS CORE_RL_magick_.lib"
	AC_DEFINE(HAVE_LIBMAGICK, 1, [Define to 1 if you have the ImageMagick libraries])
	AC_MSG_RESULT(yes)
	have_magick='yes'
    fi
    else
    AC_MSG_RESULT(no)
    fi
dnl -- check for unix
else

dnl The ImageMagick configuration can be collected with an ImageMagick
dnl routine. This allows us to simplify the configuration of all the
dnl format configuration libraries.

 if test -n "$magick_config" ; then
    LIBS="$LIB_MAGICK $magick_save_LIBS"
    AC_LINK_IFELSE([AC_LANG_PROGRAM([[#include <magick/api.h>]],
                                    [[ImageInfo info; GetImageInfo(&info);]])],
                   [passed=`expr $passed + 1`], [failed=`expr $failed + 1`])
    LIBS="$magick_save_LIBS"
    AC_MSG_CHECKING(if ImageMagick package is complete)
    if test $passed -gt 0
    then
    if test $failed -gt 0
    then
	AC_MSG_RESULT(no -- some components failed test)
        have_magick='no (failed tests)'
    else
	LIBS="$LIB_MAGICK $magick_save_LIBS"
	FMT_LIBS="$FMT_LIBS $magick_archive"
	AC_DEFINE(HAVE_LIBMAGICK, 1, [Define to 1 if you have the ImageMagick libraries])
	AC_MSG_RESULT(yes)
        have_magick='yes'
    fi
    else
        AC_MSG_RESULT(no)
    fi
  else
	AC_MSG_RESULT(no - ImageMagick configuration not found)
  fi
fi
    if test "$have_magick" != "yes"; then
        CPPFLAGS="$magick_save_CPPFLAGS"
        LIBS="$magick_save_LIBS"
        LIB_MAGICK=''
    fi
fi

AC_LANG([C++])
AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[]], [[int a = true;]])],
  [AC_DEFINE(CXX_HAS_TRUE, 1, [Define to 1 if c++ compiler defines true])],
  [AC_DEFINE(CXX_HAS_TRUE, 0)])
AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[]], [[int a = false;]])],
  [AC_DEFINE(CXX_HAS_FALSE, 1, [Define to 1 if c++ compiler defines false])],
  [AC_DEFINE(CXX_HAS_FALSE, 0)])
AC_CHECK_FUNCS(getdtablesize)

AC_LANG([C])

AC_CHECK_FUNCS(getcwd gethostname gettimeofday mkdir mkfifo mktime \
	putenv re_comp regcmp select socket strcspn strdup strerror \
	strspn strstr strtod strtol strtoul uname trunc rint \
        _Errno spawnvp _spawnvp regcomp sysmp sysconf \
        pipe _pipe _popen popen _pclose pclose random rand srandom \
	shmat getopt srand opendir _findfirst strrstr strcasecmp \
	stricmp getpid _getpid unlink _unlink getlogin isatty _isatty \
	setsockopt isnan finite )

AC_MSG_CHECKING(if RAND_MAX defined)
AC_COMPILE_IFELSE(
   [AC_LANG_PROGRAM([[#include <stdlib.h>]],
                  [[ int a = RAND_MAX; ]])],
  [AC_DEFINE(HAVE_RAND_MAX, 1, 
                  [Define to 1 if RAND_MAX is in stdlib.h])
   AC_MSG_RESULT(yes)],
  [ AC_MSG_RESULT(no) ]
)

AC_MSG_CHECKING(if signal.h defines SIGBUS)
AC_EGREP_CPP(xyzzy, 
[
#include <signal.h>
#if defined(SIGBUS)
xyzzy
#endif
], 
  [AC_DEFINE(HAVE_SIGBUS, 1, [Define to 1 if signal defines SIGBUS])
   AC_MSG_RESULT(yes)],
  [AC_MSG_RESULT(no)]
)

AC_MSG_CHECKING(if signal.h defines SIGKILL)
AC_EGREP_CPP(xyzzy, 
[
#include <signal.h>
#if defined(SIGKILL)
xyzzy
#endif
], 
  [AC_DEFINE(HAVE_SIGKILL, 1, [Define to 1 if signal defines SIGKILL])
   AC_MSG_RESULT(yes)],
  [AC_MSG_RESULT(no)])

AC_MSG_CHECKING(if signal.h defines SIGDANGER)
AC_EGREP_CPP(xyzzy, 
[
#include <signal.h>
#if defined(SIGDANGER)
xyzzy
#endif
], 
  [AC_DEFINE(HAVE_SIGDANGER, 1, [Define to 1 if signal defines SIGDANGER])
   AC_MSG_RESULT(yes)],
  [AC_MSG_RESULT(no)])

AC_MSG_CHECKING(if signal.h defines SIGPIPE)
AC_EGREP_CPP(xyzzy, 
[
#include <signal.h>
#if defined(SIGPIPE)
xyzzy
#endif
], 
  [AC_DEFINE(HAVE_SIGPIPE, 1, [Define to 1 if signal defines SIGPIPE])
   AC_MSG_RESULT(yes)],
  [AC_MSG_RESULT(no)])

AC_MSG_CHECKING(if signal.h defines SIGQUIT)
AC_EGREP_CPP(xyzzy, 
[
#include <signal.h>
#if defined(SIGQUIT)
xyzzy
#endif
], 
  [AC_DEFINE(HAVE_SIGQUIT, 1, [Define to 1 if signal defines SIGQUIT])
   AC_MSG_RESULT(yes)],
  [AC_MSG_RESULT(no)])

AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[]], [[extern char *getenv(const char *);]])],
  [AC_DEFINE_UNQUOTED(GETENV_ARG, const char *, getenv argument requires const)],
  [AC_DEFINE_UNQUOTED(GETENV_ARG, char *)])

AC_LINK_IFELSE([AC_LANG_PROGRAM([[
#include <sys/systemcfg.h>
]], [[
int n = _system_configuration.ncpus;
]])],[
AC_DEFINE_UNQUOTED(HAVE_SYSCONFIG_NCPUS, 1, 
	[Define to 1 if you have systemcfg to check for  ncpus])
],[])

dnl Check lexer. Look for flex first--if using lex, may be problem
dnl with duplicate yylineno linking errors.
m4_version_prereq([2.70], [AC_PROG_LEX([noyywrap])], [AC_PROG_LEX])
AS_IF([test "$LEX" = :], [AC_MSG_ERROR([flex or lex is required])])
if test "$LEX" = "flex" ; then
    AC_DEFINE(USING_FLEX, 1, [Define to 1 if using flex])
    LEX="flex -l"
fi
dnl Check if lexer adds a global variable yylineno
DX_LEX_YYLINENO

dnl Check yaccer.  Don't use standard AQC_PROG_YACC... We're going
dnl to create an -D as well as the make variable
AC_CHECK_PROG(yakker, bison, "bison", "yacc")
if test "$yakker" = "bison" ; then
    AC_DEFINE(USING_BISON, 1, [Define to 1 if using bison])
    YACC="bison -y"
else
    YACC=yacc
fi
dnl We are including the bison'd files; thus always using bison
AC_DEFINE(USING_BISON, 1, [Define to 1 if using bison])


dnl AC_LANG([C])

dnl Just need to check if we have them.

AS_IF([test "$with_opengl" = yes], [
    DX_CHECK_HEADERS(GL/gl.h GL/glx.h gl.h gl/device.h gl/gl.h xgl/xgl.h)
])
DX_CHECK_HEADERS( \
  DPS/XDPSlib.h DPS/dpsXclient.h DPS/psops.h Mrm/MrmPublic.h \
  X11/Composite.h X11/CompositeP.h X11/Constraint.h X11/CoreP.h X11/Intrinsic.h \
  X11/IntrinsicI.h X11/IntrinsicP.h X11/Protocols.h X11/Shell.h X11/StringDefs.h \
  X11/X.h X11/XHPlib.h X11/Xatom.h X11/Xlib.h X11/XlibXtra.h \
  X11/Xos.h X11/Xutil.h X11/cursorfont.h X11/keysym.h X11/keysymdef.h Xm/ArrowB.h \
  Xm/ArrowBG.h Xm/AtomMgr.h Xm/BulletinB.h Xm/BulletinBP.h Xm/CascadeB.h \
  Xm/CascadeBG.h Xm/Command.h Xm/CutPaste.h Xm/DialogS.h Xm/DragC.h Xm/DragDrop.h \
  Xm/DrawingA.h Xm/DrawingAP.h Xm/DrawnB.h Xm/FileSB.h Xm/Form.h Xm/FormP.h \
  Xm/Frame.h Xm/FrameP.h Xm/GadgetP.h Xm/Label.h Xm/LabelG.h Xm/LabelGP.h \
  Xm/LabelP.h Xm/List.h Xm/MainW.h Xm/ManagerP.h Xm/MenuShell.h Xm/MessageB.h \
  Xm/MwmUtil.h Xm/PanedW.h Xm/PrimitiveP.h Xm/Protocols.h Xm/PushB.h Xm/PushBG.h \
  Xm/PushBP.h Xm/RepType.h Xm/RowColumn.h Xm/Scale.h Xm/ScrollBar.h Xm/ScrolledW.h \
  Xm/ScrolledWP.h Xm/SelectioB.h Xm/SeparatoG.h Xm/SeparatoGP.h Xm/Separator.h \
  Xm/Text.h Xm/TextF.h Xm/ToggleB.h Xm/ToggleBG.h Xm/Xm.h Xm/XmP.h Xm/XmStrDefs.h \
  invent.h iop/afb.h iop/mov.h iop/pfs.h license.h \
  linux/kernel.h linux/sys.h math.h mingw32/dir.h mon.h net/if_arp.h net/route.h \
  os2.h setjmp.h starbase.c.h stddef.h stdio.h synch.h sys/access.h \
  sys/ipc.h sys/m88kbcs.h sys/mman.h sys/mode.h sys/pstat.h sys/resource.h \
  sys/svs.h sys/sysconfig.h sys/syslimits.h sys/sysmacros.h ulocks.h x11/xlibxtra.h)

dnl Need these to define themselves in dxconfig.h

AC_CHECK_HEADERS(arpa/inet.h CC/osfcn.h conio.h crypt.h ctype.h cygwin/socket.h)
AC_CHECK_HEADERS(sys/socket.h dlfcn.h errno.h fcntl.h get.h io.h limits.h malloc.h)
AC_CHECK_HEADERS(netdb.h netinet/in.h process.h pwd.h signal.h string.h)
AC_CHECK_HEADERS(strings.h sys/bsd_types.h sys/errno.h sys/file.h sys/filio.h)
AC_CHECK_HEADERS(sys/ioctl.h sys/ldr.h sys/m_wait.h sys/param.h sys/select.h)
AC_CHECK_HEADERS(sys/shm.h sys/signal.h sys/stat.h sys/sysmp.h)
AC_CHECK_HEADERS(sys/systemcfg.h sys/systeminfo.h sys/timeb.h sys/times.h sys/time.h)
AC_CHECK_HEADERS(sys/types.h sys/un.h sys/utsname.h time.h)
AC_CHECK_HEADERS(types.h unistd.h values.h wait.h)
if test "$with_x" != no; then
AC_CHECK_HEADERS([X11/Xmu/Editres.h], [], [], 
[#if HAVE_X11_INTRINSIC_H
   #include <X11/Intrinsic.h>
#endif 
])


#
# Check for XINERAMA
#
have_xinerama='no'
LIB_XINERAMA=''
AS_MESSAGE([checking for XINERAMA support ......])
failed=0;
passed=0;
AC_CHECK_HEADERS([X11/extensions/Xinerama.h], [passed=`expr $passed + 1`],
	[failed=`expr $failed + 1`],
[#if HAVE_X11_INTRINSIC_H
   #include <X11/Intrinsic.h>
#endif 
])
AC_CHECK_LIB([Xinerama],[XineramaQueryExtension],[passed=`expr $passed + 1`],
	[failed=`expr $failed + 1`], [-lXt])
    	
AC_MSG_CHECKING(if Xinerama package is complete)
if test $passed -gt 0
	then
	if test $failed -gt 0
		then
			AC_MSG_RESULT(no -- some components failed test)
        		have_xinerama='no (failed tests)'
    	else
			LIB_XINERAMA='-lXinerama'
			LIBS="$LIB_XINERAMA $LIBS"
			AC_DEFINE(HAVE_XINERAMA, 1, [Define to 1 if you have the Xinerama libraries])
			AC_MSG_RESULT(yes)
        	have_xinerama='yes'
    fi
else
    AC_MSG_RESULT(no)
fi


fi

AC_CHECK_HEADERS([net/if.h], [], [], [
AC_INCLUDES_DEFAULT
#if HAVE_SYS_SOCKET_H
# include <sys/socket.h>
#endif
])

AC_MSG_CHECKING(for O_RDONLY)
AC_COMPILE_IFELSE([AC_LANG_PROGRAM([[
#if defined(HAVE_FCNTL_H)
#include <fcntl.h>
#endif
]], [[
int i = O_RDONLY;
]])],[
AC_MSG_RESULT([yes])
],[
AC_MSG_RESULT([no])
AC_DEFINE_UNQUOTED(O_RDONLY, _O_RDONLY, [O_RDONLY is defined somewhere])
])

if test "$ARCH" = "intelnt" ; then
    AC_CHECK_HEADERS([winbase.h wingdi.h winioctl.h winsock.h], [], [], 
	[ #if HAVE_WINDOWS_H
	  #include <windows.h>
	  #endif
])
fi

DX_CHECK_STAT

AC_LANG([C++])

dnl Need these to define themselves for C++

AC_CHECK_HEADERS(CC/libc.h direct.h dirent.h iostream iostream.h regex.h)
AC_CHECK_HEADERS(stream stream.h)
AC_CHECK_HEADERS(sstream strstream.h strstrea.h sysent.h)
AC_CHECK_HEADERS(fstream fstream.h)
AC_CHECK_HEADERS([regexp.h], [], [], 
[  #define INIT      const char *sp = "";
   #define GETC()    (*sp++)
   #define PEEKC()   (*sp)
   #define UNGETC(c)  (--sp)
   #define RETURN(pointer) return(pointer);
   #define ERROR(val)  /**/
])

AC_CHECK_LIB(socket, socket)
AC_CHECK_LIB(nsl, inet_addr)
AC_CHECK_LIB(gen, regex)
AC_CHECK_LIB(regex, regcomp)
AC_CHECK_LIB(REXP, regcomp)

DX_STREAM_O2

dnl AC_LANG([C++])

AC_LINK_IFELSE([AC_LANG_PROGRAM([[
#include <unistd.h>
]], [[
char buf[32];
gethostname(buf, 32);
]])],[AC_DEFINE_UNQUOTED(REQUIRES_GETHOSTNAME_DECLARATION, 0, 
	Define to 1 if gethostname needs declared)],[AC_DEFINE_UNQUOTED(REQUIRES_GETHOSTNAME_DECLARATION, 1)])

AC_LINK_IFELSE([AC_LANG_PROGRAM([[
#include <strings.h>
]], [[
char buf[32];
bzero(buf, (size_t)32);
]])],
  [AC_DEFINE_UNQUOTED(REQUIRES_BZERO_DECLARATION, 0, Define to 1 if bzero needs declared)],
  [AC_DEFINE_UNQUOTED(REQUIRES_BZERO_DECLARATION, 1)])

dnl The following DX_HEADER... check changes the ext to .C so must be C++
dnl AC_LANG([C++])

DX_HEADER_HAS_SYMBOL(math.h, M_PI)
DX_HEADER_HAS_SYMBOL(math.h, M_SQRT2)
DX_HEADER_HAS_SYMBOL(sys/stat.h, S_ISDIR)
DX_HEADER_HAS_SYMBOL(sys/mode.h, S_ISDIR)
DX_HEADER_HAS_SYMBOL(sys/sysmp.h, sysmp)

AC_LANG([C])

dnl Checks for library functions.
AC_FUNC_MEMCMP
AC_FUNC_FORK([])
AC_FUNC_VPRINTF

DX_CHECK_TYPE(uint, unsigned int)
dnl Keep the legacy type without rewriting std::byte in downstream C++ headers.
dnl Like DX_CHECK_TYPE, include the Windows SDK when probing its native types.
AC_CHECK_TYPE([byte], [AC_DEFINE([DX_HAVE_BYTE_TYPE], [1],
    [Define if the platform already supplies byte.])], [],
    [AC_INCLUDES_DEFAULT
#if HAVE_WINDOWS_H
# include <windows.h>
#endif
])
AH_VERBATIM([dx_byte_type], [
#ifndef DX_HAVE_BYTE_TYPE
#ifndef DX_BYTE_TYPE_DEFINED
#define DX_BYTE_TYPE_DEFINED 1
typedef signed char byte;
#endif
#endif])
dnl Numerical TYPE_BYTE data must not use the Windows RPC byte typedef.
AH_VERBATIM([dx_numeric_byte_type], [
#ifndef DX_NUMERIC_BYTE_DEFINED
#define DX_NUMERIC_BYTE_DEFINED 1
#include <limits.h>
#if CHAR_BIT != 8 || SCHAR_MIN != -128 || SCHAR_MAX != 127
#error "OpenDX requires an 8-bit signed char for TYPE_BYTE"
#endif
typedef signed char dx_byte;
#endif])
DX_CHECK_TYPE(ubyte, unsigned char)
DX_CHECK_TYPE(short, short)
DX_CHECK_TYPE(ushort, unsigned short)
DX_CHECK_TYPE(ulong, unsigned long)
DX_CHECK_TYPE(int8, char)
DX_CHECK_TYPE(uint8, unsigned char)
DX_CHECK_TYPE(int16, short)
DX_CHECK_TYPE(uint16, unsigned short)
DX_CHECK_TYPE(int32, int)
DX_CHECK_TYPE(uint32, unsigned int)
dnl The Windows SDK uses int64 as a member name. A macro would rewrite it,
dnl and long is only 32 bits on 64-bit Windows. Use stdint.h types on MinGW.
AS_IF([test "$ARCH" != mingw], [
    DX_CHECK_TYPE(int64, long)
    DX_CHECK_TYPE(uint64, unsigned long)
])
DX_CHECK_TYPE(float64, double)

if test "$ARCH" != "intelnt" ; then
    DX_CHECK_TYPE(__int64, long long)
    DX_CHECK_TYPE(float32, float)
fi

AC_C_BIGENDIAN

AC_LANG([C++])

AC_MSG_CHECKING([for signal argument list in C++])
AC_LINK_IFELSE([AC_LANG_PROGRAM([[
#include <signal.h>
extern "C" void foo(int bar, ...){}
]], [[
signal(SIGBUS, foo);
]])],[
AC_MSG_RESULT([alternate])
AC_DEFINE_UNQUOTED(ALTERNATE_CXX_SIGNAL, 1, 
	[Define to 1 to use alternate signal argument list in C++])
],[
AC_MSG_RESULT([standard])
])

AC_LANG([C])

DX_CHECK_SELECT_ARG
DX_CHECK_SOCK_LENGTH_TYPE

DX_NEEDS_STDCXX

dnl since we statically link the hw-dependent renderer dxexec links need GL
DX_GL_LINK_LIBS=""
AS_IF([test "$with_opengl" = yes], [DX_GL_LINK_LIBS="-lGL"])

LOCALMAKE="include local.mk"

if test "$with_ddx" = 'yes' ; then
    AC_DEFINE(DDX, 1, [Define to 1 to enable distributed DX])
fi

if test "$with_smp_linux" = 'yes' ; then
    AC_DEFINE(ENABLE_SMP_LINUX, 1, [Define to 1 to enable SMP Linux version])
else
    AC_DEFINE(ENABLE_SMP_LINUX, 0)
fi

AC_ARG_ENABLE([dynamic-modules],
    [AS_HELP_STRING([--disable-dynamic-modules], [disable loading custom executable modules in restricted builds])],
    [], [enable_dynamic_modules=yes])
AS_CASE([$enable_dynamic_modules],
    [yes], [],
    [no], [AC_DEFINE([DX_DISABLE_DYNAMIC_MODULES], [1], [disable loading custom executable modules in restricted builds])],
    [AC_MSG_ERROR([--enable-dynamic-modules accepts only yes or no])])

dnl Enable instrumentation only after all compiler and linker probes.
dnl Keep instrumentation out of the configure-time probes.
AC_ARG_ENABLE([coverage],
    [AS_HELP_STRING([--enable-coverage],
        [build with GCC-compatible coverage instrumentation])],
    [], [enable_coverage=no])
AS_CASE([$enable_coverage],
    [yes], [
        CFLAGS="$CFLAGS --coverage"
        CXXFLAGS="$CXXFLAGS --coverage"
        LDFLAGS="$LDFLAGS --coverage"
    ],
    [no], [],
    [AC_MSG_ERROR([--enable-coverage accepts only yes or no])])

AC_CONFIG_FILES([ Makefile \
	bin/Makefile \
	bin/dx \
	bin/mdf2c \
	doc/Makefile \
	fonts/Makefile \
	help/Makefile \
	html/Makefile \
	html/images/Makefile \
	html/pages/Makefile \
	include/Makefile \
	include/dx/Makefile \
	lib/Makefile \
	man/Makefile \
	man/catl/Makefile \
	man/manl/Makefile \
	src/Makefile \
	src/exec/Makefile \
	src/exec/dpexec/Makefile \
	src/exec/dpexec/local.mk \
	src/exec/dxexec/Makefile \
	src/exec/dxmods/Makefile \
	src/exec/dxmods/local.mk \
	src/exec/hwrender/Makefile \
	src/exec/hwrender/gl/Makefile \
	src/exec/hwrender/opengl/Makefile \
	src/exec/hwrender/starbase/Makefile \
	src/exec/hwrender/xgl/Makefile  \
	src/exec/libdx/Makefile \
	src/exec/libdx/local.mk \
	src/misc/Makefile \
	src/misc/arch.mak \
	src/uipp/Makefile \
	src/uipp/base/Makefile \
	src/uipp/dxl/Makefile \
	src/uipp/dxui/Makefile \
	src/uipp/dxuilib/Makefile \
	src/uipp/dxuilib/local.mk \
	src/uipp/java/Makefile \
	src/uipp/java/dx/Makefile \
	src/uipp/java/dx/protocol/Makefile \
	src/uipp/java/dx/protocol/server/Makefile \
	src/uipp/java/dx/runtime/Makefile \
	src/uipp/java/layout/Makefile \
	src/uipp/java/server/Makefile \
	src/uipp/java/server/macros/Makefile \
	src/uipp/java/server/dxserver.paths \
	src/uipp/java/server/startserver \
	src/uipp/java/dx/client/Makefile \
	src/uipp/java/dx/net/Makefile \
	src/uipp/mb/Makefile \
	src/uipp/prompter/Makefile \
	src/uipp/startup/Makefile \
	src/uipp/tutor/Makefile \
	src/uipp/ui/Makefile \
	src/uipp/widgets/Makefile \
	windows/Makefile ])
AC_OUTPUT

# OpenDX configuration summary (begin).
# Keep requested options distinct from detected optional dependencies.
dx_summary_feature ()
{
    if test "$2" = no; then
        printf '  %-32s %s\n' "$1:" "disabled"
    elif test "$3" = yes; then
        printf '  %-32s %s\n' "$1:" "enabled"
    else
        printf '  %-32s %s\n' "$1:" "unavailable"
        printf '  WARNING: %s\n' "$4"
    fi
}

dx_summary_prefix=$prefix
if test "$dx_summary_prefix" = NONE; then
    dx_summary_prefix=$ac_default_prefix
fi

printf '\nOpenDX %s configuration summary\n' "$VERSION_STRING"
printf '  %-32s %s\n' \
    "Host:" "$host" \
    "Architecture:" "$ARCH" \
    "Installation prefix:" "$dx_summary_prefix" \
    "C compiler:" "$CC" \
    "C++ compiler:" "$CXX" \
    "CFLAGS:" "$CFLAGS" \
    "CXXFLAGS:" "$CXXFLAGS" \
    "CPPFLAGS:" "$CPPFLAGS" \
    "LDFLAGS:" "$LDFLAGS"

dx_with_gui=yes
AS_IF([test "$with_x" = no], [dx_with_gui=no])
printf '\nBuild options (requested):\n'
printf '  %-32s %s\n' \
    "X11 GUI:" "$dx_with_gui" \
    "OpenGL hardware rendering:" "$with_opengl" \
    "SMP Linux:" "$with_smp_linux" \
    "Distributed DX:" "$with_ddx" \
    "New keyboard layout:" "$with_new_keylayout" \
    "Build libDX:" "$with_buildlibdx" \
    "Install HTML documentation:" "$with_installhtml" \
    "Large file support:" "${enable_largefile:-yes}" \
    "Large arenas:" "$with_large_arenas" \
    "Static ImageMagick:" "$with_smagick" \
    "Coverage instrumentation:" "$enable_coverage" \
    "Shared libraries:" "$enable_shared" \
    "Static libraries:" "$enable_static"

printf '\nOptional features (detected):\n'
dx_summary_feature "HDF (HDF4)" "$with_hdf" "$have_hdf" \
    "HDF4 headers or libraries not usable; HDF4 support disabled."
dx_summary_feature "CDF" "$with_cdf" "$have_cdf" \
    "CDF headers or libraries not usable; CDF support disabled."
dx_summary_feature "NetCDF" "$with_netcdf" "$have_netcdf" \
    "NetCDF headers or libraries not usable; NetCDF support disabled."
dx_summary_feature "TIFF" "$with_tiff" "$have_tiff" \
    "TIFF headers or libraries not usable; TIFF support disabled."
dx_summary_feature "ImageMagick" "$with_magick" "$have_magick" \
    "Compatible ImageMagick headers or libraries not usable; ImageMagick support disabled."
dx_summary_feature "JavaDX" "$dx_javadx_requested" "$with_javadx" \
    "Required Java tools or JNI headers not usable; JavaDX disabled."
dx_summary_feature "XPM" "$dx_with_gui" "$have_xpm" \
    "XPM headers or libraries not usable; XPM support disabled."
dx_summary_feature "Xinerama" "$dx_with_gui" "$have_xinerama" \
    "Xinerama headers or libraries not usable; Xinerama support disabled."
dx_summary_feature "Native help GIF decoder" "$with_gif" "$dx_have_help_gif" \
    "giflib 5.1+ headers or libraries not usable; native help illustrations will not be displayed. Install giflib-devel (RPM) or libgif-dev (Debian/Ubuntu), then reconfigure."
if test "$dx_have_help_gif" = yes && test "$with_installhtml" != yes; then
    printf '  WARNING: HTML documentation installation disabled; native help illustrations require the installed HTML image assets.\n'
fi
printf '\n'
# OpenDX configuration summary (end).
