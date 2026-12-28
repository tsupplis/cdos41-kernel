# CHDIR — RASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

CMDINFO=cmdinfo
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd

TOOLS=chdir.cmd
OBJECTS=chdir.obj path.obj derror.obj

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS)

LOCAL_INCLUDES=$(wildcard *.a86 *.lib *.equ *.dat *.def *.h *.dcl)
$(OBJECTS): $(LOCAL_INCLUDES) Makefile

# Assemble relocatable objects; retain the module-specific linker layout.
%.obj: %.a86 Makefile $(wildcard *.lib *.equ *.def *.inc)
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	rm -f *.sys *.loc *.cmd *.obj *.h86 *.hex *.sym *.lin *.lst *.prn *.log
	rm -f *.mp? *.lnk *.map *.exe *.com

chdir.cmd: $(OBJECTS) Makefile
	@$(LINK86) 'chdir,path,derror' > chdir-link.log 2>&1; result=$$?; cat chdir-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' chdir-link.log
	@test -s $@
	$(CMDINFO) $@

chdir.obj: d.a86 Makefile

test: all tests/groups.txt
	@set -e; for f in $(TOOLS); do $(CMDINFO) $$f; done
	@report=$$(cmdinfo chdir.cmd) && \
	    printf '%s\n' "$$report" | sed -n 's/.*TYPE(\([^)]*\)).*/\1/p' | diff tests/groups.txt -
