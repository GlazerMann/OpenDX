## ##################################################################
##
## File:	Makefile.am
##
## Version:	$Id: Makefile.am,v 1.26 2006/11/12 10:31:23 ijs Exp $
##
## dxhdf5 Project, University of Colorado
##
## ##################################################################

# installation directories
modulesdir = $(prefix)/modules_@DXARCH@

# to be installed
bin_SCRIPTS = dxhdf5
modules_DATA = dxhdf5.mdf all.mdf libdxhdf5.config.log

AM_CPPFLAGS = @HDF5_INCDIR@ @DX_INCDIR@ -I$(srcdir)/../dxhdf5base

# the library to be built and installed
modules_LTLIBRARIES = libdxhdf5.la

libdxhdf5_la_SOURCES = dxhdf5.cpp ImportHDF5Field.cpp	\
ImportHDF5Species.cpp
libdxhdf5_la_LIBADD = ../dxhdf5base/libdxhdf5base.la @HDF5_LIBDIR@	\
-lhdf5_cpp -lhdf5
libdxhdf5_la_LDFLAGS = -module @AIX_IMPORT_FLAG@

# for cleaning
CLEANFILES = all.mdf dxhdf5.mdf libdxhdf5.config.log
DISTCLEANFILES = dxhdf5.mdf.tmp

# for producing the libdxhdf5.config.log file
libdxhdf5.config.log: ../config.log
	cp ../config.log libdxhdf5.config.log

# for producing the dxhdf5.mdf file
dxhdf5.mdf: dxhdf5.mdf.tmp libdxhdf5.la
	@dlname=`sed -n -e "s/dlname='\(.*\)'/\1/p" ./libdxhdf5.la`;	\
									\
	if test -z "$${dlname}"; then					\
	       echo "Error: cannot find dlname.";			\
	       exit 1;							\
	fi;								\
									\
	sed -e "s/@dlname@/$${dlname}/"					\
		./dxhdf5.mdf.tmp > ./dxhdf5.mdf

# for producing the all.mdf file
all.mdf: dxhdf5.mdf
	@if test -d "$(prefix)/modules_@DXARCH@"; then			\
			MODULES=`cd $(prefix)/modules_@DXARCH@;		\
				    ls | grep '\.mdf$$'`;		\
		else							\
			MODULES="";					\
	fi;								\
									\
	if test -r ./all.mdf; then rm -f ./all.mdf; fi;			\
									\
	for i in $$MODULES; do						\
	  if test "$$i" != "all.mdf" -a "$$i" != "dxhdf5.mdf"; then	\
	       echo "Adding $(prefix)/modules_@DXARCH@/$$i to all.mdf";	\
	       cat $(prefix)/modules_@DXARCH@/$$i >> ./all.mdf;		\
	       echo "" >> ./all.mdf;					\
	  fi;								\
	done;								\
									\
	echo " Adding dxhdf5.mdf to all.mdf";				\
	cat ./dxhdf5.mdf >> ./all.mdf;					\
	echo "" >> ./all.mdf

