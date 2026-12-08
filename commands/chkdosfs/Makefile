# CHKDOSFS — native DR C and RASM86 build.
# all builds CHKDOSFS.CMD; check validates it; clean removes generated outputs.
DRC86=drccpm_cc
RASM86=pcdev_rasm86
DRCLINK86=drccpm_link
CMDINFO=cmdinfo
TOOLS=chkdosfs.cmd
OBJECTS=chkdosfs.obj fat.obj check.obj native.obj os.obj

.PHONY: all check check-c check-live clean
.DELETE_ON_ERROR:
all: $(TOOLS)
check: all check-c
	$(PYTHON) test/parameters.py
	$(CMDINFO) chkdosfs.cmd

chkdosfs.cmd: $(OBJECTS) Makefile
	@$(DRCLINK86) chkdosfs=chkdosfs,fat,check,native,os > chkdosfs-link.log 2>&1; result=$$?; cat chkdosfs-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' chkdosfs-link.log
	$(CMDINFO) $@

%.obj: %.c Makefile chkdosfs.h
	@$(DRC86) -o$@ $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@! grep -qiE '(^|[[:space:]:])error([[:space:]:]|[0-9]|$$)|[1-9][0-9]* error\(s\) detected|fatal' $*.log
	@test -s $@
%.obj: %.a86 Makefile
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log
	@test -s $@
clean:
	$(RM) *.cmd *.obj *.h86 *.hex *.lst *.sym *.log *.lin *.prn *.mp? *.lnk *.map

PYTHON=python3

check-c: all
	$(PYTHON) test/check.py
	$(PYTHON) test/safety.py
	$(PYTHON) test/contiguous.py
	$(PYTHON) test/directories.py
	$(PYTHON) test/reads.py
	$(PYTHON) test/reporting.py

# Requires the local kernel and boot track; uses disposable images only.
check-live: all
	$(PYTHON) test/live.py
	$(PYTHON) test/live.py --fat16
	$(PYTHON) test/live.py --repair
	$(PYTHON) test/live.py --fat16 --repair
	$(PYTHON) test/live.py --recover
	$(PYTHON) test/live.py --fat16 --recover
	$(PYTHON) test/live.py --deleted
	$(PYTHON) test/live.py --contiguous
	$(PYTHON) test/live.py --fat16 --contiguous
	$(PYTHON) test/live.py --directories
	$(PYTHON) test/live.py --fat16 --directories
	$(PYTHON) test/live.py --recover --read-test
	$(PYTHON) test/live.py --fat16 --read-test
	$(PYTHON) test/live.py --fat16 --directories --read-test
