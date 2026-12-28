# RMDIR — RASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

PYTHON=python3
CMDINFO=cmdinfo
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd

TOOLS=rmdir.cmd
OBJECTS=rmdir.obj path.obj derror.obj

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS)

rmdir.cmd: $(OBJECTS) Makefile
	@$(LINK86) 'rmdir=rmdir,path,derror' > rmdir-link.log 2>&1; result=$$?; cat rmdir-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' rmdir-link.log
	@test -s $@
	$(CMDINFO) $@

rmdir.obj: rmdir.a86 d.a86 Makefile
path.obj: path.a86 Makefile
derror.obj: derror.a86 Makefile

# Assemble relocatable objects; retain the module-specific linker layout.
%.obj: %.a86 Makefile $(wildcard *.lib *.equ *.def *.inc)
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	rm -f *.obj *.h86 *.hex *.lst *.sym *.log *.cmd *.loc *.lnk *.mp? *.map

test: all tests/groups.txt
	$(CMDINFO) $(TOOLS)
	@report=$$(cmdinfo rmdir.cmd) && \
	    printf '%s\n' "$$report" | sed -n 's/.*TYPE(\([^)]*\)).*/\1/p' | diff tests/groups.txt -
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_check.py
