# INITDIR — DR PL/I-86 / RASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

CMDINFO=cmdinfo
RASM86=pcdev_rasm86
PLI86=drplicpm_pc
PLILINK86=drplicpm_link
LINK86=pcdev_linkcmd
EMU2=emu2
PLIOBJFIX=drpli_objfix
PYTHON=python3

TOOLS=initdir.cmd

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS)

# PL/I startup needs 41h paragraphs above DATA. Round the total to 24 KiB.
# LINK86 ADD is relative to the loaded DATA (420h + 1E0h = 600h paragraphs).
%.cmd %.sym: %.obj initdira.obj diomod.obj Makefile
	$(PLILINK86) initdir [locals],initdira,diomod '[data[add[1e0]]]'
	$(CMDINFO) initdir.cmd

# Recompile after declarations or the object converter change. Old converted
# objects cannot recover the reserved DATA storage removed by a faulty tool.
initdir.obj: initdir.pli initdira.dcl diomod.dcl Makefile $(shell command -v $(PLIOBJFIX))
	$(PLI86) $< \$$dl
	$(PLIOBJFIX) $@

diomod.obj: diomod.a86 Makefile
	$(RASM86) $<

initdira.obj: initdira.a86 Makefile
	$(RASM86) $<

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	rm -f *.sys *.loc *.cmd *.obj *.h86 *.sym *.lin *.lst *.prn
	rm -f *.loc *.mp? *.lnk

test: all initdir.sym
	$(CMDINFO) $(TOOLS)
	@$(CMDINFO) initdir.cmd | grep -q 'TYPE(02,DATA).*MIN([^)]*=24576)' || \
	  { echo "initdir.cmd: expected 24 KiB DATA minimum"; exit 1; }
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_xfcb.py $(RASM86) $(LINK86) $(EMU2)
