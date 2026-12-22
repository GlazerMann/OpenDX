## ############################################################
##
## File:	Makefile.am
##
## Version:	$Id: Makefile.am,v 1.27 2006/12/08 09:47:10 ijs Exp $
##
## dxhdf5 Project, University of Colorado
##
## ############################################################ 

ACLOCAL_AMFLAGS = -I ./config
AUTOMAKE_OPTIONS = foreign

LIBSUBDIRS = dxhdf5base
CXXSUBDIRS = $(LIBSUBDIRS) modules
SUBDIRS = $(CXXSUBDIRS) docs samples config

EXTRA_DIST = LICENSE README.historical tests/test_imports.py tests/generate_fixtures.py tests/test_launcher.py

# For printing information on how to use dxhdf5
install-data-local:
	@echo ""
	@echo "***************************************************"
	@echo ""
	@echo "In order to use OpenDX with all loadable modules,"
	@echo "also the ones installed before installing dxhdf5,"
	@echo "use this command:"
	@echo "dx -mdf $(prefix)/modules_@DXARCH@/all.mdf"
	@echo ""
	@echo "It may useful to set this up as an alias."
	@echo ""
	@echo "---------------------------------------------------"
	@echo ""
	@echo "In order to use OpenDX with dxhdf5 only, use this"
	@echo "command:"
	@echo "dxhdf5"
	@echo ""
	@echo "You may pass to this command any arguments which"
	@echo "you can pass to the dx command."
	@echo ""
	@echo "The dxhdf5 command is located in:"
	@echo "$(prefix)/bin"
	@echo ""
	@echo "***************************************************"
	@echo ""


