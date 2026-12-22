## Process this file with automake to produce Makefile.in

AM_CPPFLAGS = -I$(top_builddir)/include -I${top_srcdir}/include -D@ARCH@

dxbindir = $(prefix)/bin
noinst_PROGRAMS = dxlocal
archmakdir = $(prefix)/dx/lib_$(ARCH)
archmak_DATA = arch.mak

dxlocal_SOURCES = dx.c utils.c

noinst_HEADERS = dx.h utils.h

install-exec-local:
	if test -n "@INSTALL_BIN_PROGRAM@"; then \
		$(MKDIR_P) "$(DESTDIR)$(prefix)/dx/bin_$(ARCH)" && \
		$(INSTALL_PROGRAM) dxlocal@EXEEXT@ "$(DESTDIR)$(prefix)/dx/bin_$(ARCH)/@INSTALL_BIN_PROGRAM@@EXEEXT@"; \
	fi

uninstall-local:
	if test -n "@INSTALL_BIN_PROGRAM@"; then \
		rm -f "$(DESTDIR)$(prefix)/dx/bin_$(ARCH)/@INSTALL_BIN_PROGRAM@@EXEEXT@"; \
	fi
