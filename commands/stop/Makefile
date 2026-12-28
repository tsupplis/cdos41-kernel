# STOP - build the reconstructed PL/M command and the assembly reference.
ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd
INTEL_PLM86=intel_plm86
PYTHON=python3

.PHONY: all test clean
.DELETE_ON_ERROR:

all: stop.cmd

scd3.obj: scd3.a86 Makefile
	@$(RASM86) $< > scd3.log 2>&1; result=$$?; cat scd3.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' scd3.log
	@test -s $@

stop.obj: stop.plm Makefile
	@$(INTEL_PLM86) $< debug 'optimize(3)' xref > stop.log 2>&1; \
	  result=$$?; cat stop.log; test $$result -eq 0
	@grep -qiE 'COMPILATION COMPLETE[.[:space:]]+[0-9]+ WARNINGS,[[:space:]]+0 ERRORS' stop.log
	@test -s $@

stop.cmd: scd3.obj stop.obj Makefile
	@$(LINK86) 'stop=scd3,stop[data[origin[0],max[0]]]' > stop-link.log 2>&1; \
	  result=$$?; cat stop-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|error|unable|cannot|invalid|fatal' stop-link.log
	@test -s $@

clean:
	$(RM) -r tests/work
	$(RM) stop.cmd stop.obj stop.log stop.lst stop.lin stop.sym stop-link.log
	$(RM) scd3.obj scd3.log scd3.lst scd3.sym

KERNEL ?= ../../kernel/tests/work
ORDER ?= ../../tools/pack_floppy_order.py

test: all $(KERNEL)/os.img
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_stop_check.py stop.cmd; \
	cp ../../media/diskdefs tests/work/; \
	python3 -B $(ORDER) untwist $(KERNEL)/os.img tests/work/system.raw; \
	(cd tests/work && cpmcp -f ccpm86-320 system.raw $(abspath ../pip/pip4.cmd) 0:PIP.CMD); \
	python3 -B $(ORDER) twist tests/work/system.raw tests/work/os.img; \
	python3 tests/test_live.py
