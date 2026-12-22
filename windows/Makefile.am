## Process this file with automake to produce Makefile.in

EXTRA_DIST = ar cc cpp cxx lib mkdep msenv ranlib README

install-exec-local:
	if test "@ARCH@" = "intelnt"; then \
		$(MKDIR_P) "$(DESTDIR)$(prefix)/dx/bin_intelnt" && \
		for file in $(EXTRA_DIST); do \
			$(INSTALL) "$(srcdir)/$$file" "$(DESTDIR)$(prefix)/dx/bin_intelnt/$$file" || exit 1; \
		done; \
	fi

uninstall-local:
	if test "@ARCH@" = "intelnt"; then \
		for file in $(EXTRA_DIST); do \
			rm -f "$(DESTDIR)$(prefix)/dx/bin_intelnt/$$file" || exit 1; \
		done; \
	fi
