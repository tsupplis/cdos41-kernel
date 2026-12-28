# ECHO — native RASM86/LINKCMD build.
# all builds ECHO.CMD; test validates it; clean removes outputs.
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd
CMDINFO=cmdinfo
CMDMOD=cmdmod
TOOLS=echo.cmd
OBJECTS=echo.obj

.PHONY: all test clean
.DELETE_ON_ERROR:
all: $(TOOLS)

echo.cmd: $(OBJECTS) Makefile
	@$(LINK86) 'echo=echo[data[origin[0],max[0]]]' > echo-link.log 2>&1; result=$$?; cat echo-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' echo-link.log
	@test -s $@
	$(CMDMOD) -f 1=1 $@
	$(CMDINFO) $@
%.obj: %.a86 Makefile
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log
	@test -s $@
clean:
	$(RM) -r tests/work
	$(RM) *.cmd *.exe *.obj *.h86 *.hex *.lst *.sym *.log *.lin *.prn *.mp? *.lnk *.map

test: all tests/groups.txt
	$(CMDINFO) echo.cmd
	@set -e; for file in echo.cmd; do \
	    flags=$$(od -An -tu1 -j127 -N1 "$$file"); \
	    test $$((flags & 2)) -eq 2 || { echo "$$file: missing TAIL=KEEP"; exit 1; }; \
	done
	@report=$$(cmdinfo echo.cmd) && \
	    printf '%s\n' "$$report" | sed -n 's/.*TYPE(\([^)]*\)).*/\1/p' | diff tests/groups.txt -
