# PATH — RASM86 build.
# all builds local outputs; test validates them; clean removes generated files.
# NPATH.LIB is shared with TMP/BATCH; PATHX.A86 remains the legacy DOS reference.
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd
CMDINFO=cmdinfo
CMDMOD=cmdmod
TOOLS=path.cmd
OBJECTS=path.obj

.PHONY: all test clean
.DELETE_ON_ERROR:
all: $(TOOLS)

path.obj: path.a86 npath.lib pdata.lib Makefile
	@$(RASM86) $< > path.log 2>&1; result=$$?; cat path.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' path.log

path.cmd: $(OBJECTS) Makefile
	@$(LINK86) 'path=path[data[origin[0],max[0]]]' > path-link.log 2>&1; result=$$?; cat path-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' path-link.log
	@test -s $@
	$(CMDMOD) -f 1=1 $@
	$(CMDINFO) $@

# Validate native format, case-preserving tail.

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	$(RM) *.cmd *.obj *.h86 *.hex *.sym *.lst *.log *.lin *.prn *.lnk *.map *.mp? *.exe *.com

test: all tests/groups.txt
	$(CMDINFO) path.cmd
	@set -e; for file in path.cmd; do \
	    flags=$$(od -An -tu1 -j127 -N1 "$$file"); \
	    test $$((flags & 2)) -eq 2 || { echo "$$file: missing TAIL=KEEP"; exit 1; }; \
	done
	@report=$$(cmdinfo path.cmd) && \
	    printf '%s\n' "$$report" | sed -n 's/.*TYPE(\([^)]*\)).*/\1/p' | diff tests/groups.txt -
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_path_unit.py
