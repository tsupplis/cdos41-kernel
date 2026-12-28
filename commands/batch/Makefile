# BATCH — RASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

CMDINFO=cmdinfo
CMDMOD=cmdmod
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd

TOOLS=batch.cmd
OBJECTS=batch.obj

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

batch.cmd: $(OBJECTS) Makefile
	@$(LINK86) 'batch[dat[max[0]]]' > batch-link.log 2>&1; result=$$?; cat batch-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' batch-link.log
	@test -s $@
	$(CMDMOD) -f 1=1 $@
	$(CMDINFO) $@

KERNEL ?= ../../kernel/tests/work
ORDER ?= ../../tools/pack_floppy_order.py
GUEST_COMMANDS = batch.cmd ../era/era.cmd ../type/type.cmd ../dir/dir.cmd ../ren/ren.cmd ../chdir/chdir.cmd ../mkdir/mkdir.cmd ../rmdir/rmdir.cmd ../show/show.cmd ../set/set.cmd ../date/date.cmd ../sdir/sdir.cmd ../ed/ed.cmd ../ver/ver.cmd ../era/eraq.cmd ../rename/ren.exe ../stop/stop.cmd

test: all $(KERNEL)/os.img $(GUEST_COMMANDS) ../pip/pip4.cmd $(ORDER)
	@set -e; for f in $(TOOLS); do $(CMDINFO) $$f; done
	@set -e; for file in batch.cmd; do \
	    flags=$$(od -An -tu1 -j127 -N1 "$$file"); \
	    test $$((flags & 2)) -eq 2 || { echo "$$file: missing TAIL=KEEP"; exit 1; }; \
	done
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	cp ../../media/diskdefs tests/work/; \
	python3 -B $(ORDER) untwist $(KERNEL)/os.img tests/work/system.raw; \
	(cd tests/work && cpmcp -f ccpm86-320 system.raw $(abspath $(GUEST_COMMANDS)) 0:); \
	(cd tests/work && cpmchattr -f ccpm86-320 system.raw s 0:BATCH.CMD); \
	(cd tests/work && cpmcp -f ccpm86-320 system.raw $(abspath ../pip/pip4.cmd) 0:PIP.CMD); \
	python3 -B $(ORDER) twist tests/work/system.raw tests/work/os.img; \
	python3 tests/test_batch_expand_unit.py; \
	python3 tests/test_batch_string_unit.py; \
	python3 tests/test_batch_for_unit.py; \
	python3 tests/test_batch_call_unit.py; \
	python3 tests/test_batch.py; \
	python3 tests/test_batch_language.py; \
	python3 tests/test_batch_expand.py; \
	python3 tests/test_batch_if.py; \
	python3 tests/test_batch_string.py; \
	python3 tests/test_batch_status.py; \
	python3 tests/test_batch_for.py; \
	python3 tests/test_batch_call.py; \
	python3 tests/test_exit_check.py
