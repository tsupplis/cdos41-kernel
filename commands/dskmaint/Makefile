# DSKMAINT — Intel PL/M-86 / RASM86 / ASM86 / Intel ASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

CMDINFO=pcdev_cmdinfo
ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
H862BIN=pcdev_h862bin
BIN2ASM=pcdev_bin2asm
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd
EMU2=emu2
INTEL_PLM86=intel_plm86
INTEL_ASM86=intel_asm86

TOOLS=dskmaint.cmd
OBJECTS=squiddm1.obj squiddm2.obj squiddm3.obj display.obj system.obj pccrt.obj screen.obj help1.obj help2.obj func10.obj

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS) boottrack.bin

squiddm3.obj squiddm3.sym: bootsect.inc loader.inc dosbootx.inc

LOCAL_INCLUDES=$(wildcard *.a86 *.lib *.equ *.dat *.def *.h *.dcl)
$(OBJECTS): $(LOCAL_INCLUDES) Makefile

# Assemble relocatable objects; retain the module-specific linker layout.
%.obj %.sym: %.a86 Makefile $(wildcard *.lib *.equ *.def)
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log

# Compile PL/M sources; declarations and Makefile changes trigger recompilation.
%.obj: %.plm Makefile $(wildcard *.lit *.def *.equ *.lib *.h *.dcl *.ext)
	@$(INTEL_PLM86) $< debug 'optimize(3)' xref > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE '(^|[[:space:],])0 ERRORS' $*.log

# Assemble absolute groups for GENCMD.
%.h86: %.a86 $(LOCAL_INCLUDES) Makefile
	@$(ASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'NUMBER OF ERRORS: +0' $*.log

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	rm -f *.sys *.loc *.cmd *.obj *.h86 *.hex *.sym *.lin *.lst *.prn *.log
	rm -f *.mp? *.lnk *.map *.exe *.com dosbootx.raw dosbootx.bin dosbootx.inc dskmaint.inp dskmaint.raw dskraw.inp
	rm -f bootsect.bin loader.bin boottrack.bin boottrack.bin.tmp bootsect.inc loader.inc

help1.obj: help1.a86 Makefile
	$(INTEL_ASM86) $<

# GENCMD supplies the CODE group header. Keep its temporary image distinct
# from runnable commands and extract the same 512 bytes the OEM SID step used.
dosbootx.raw: %.raw: %.h86 Makefile
	$(GENCMD) $<
	mv $*.cmd $@

dosbootx.bin: dosbootx.raw Makefile
	$(CMDINFO) $< | grep 'HDR(0) TYPE(01,CODE).* LEN(512)$$'
	dd if=$< of=$@ bs=128 skip=1 count=4
	test "$$(wc -c < $@)" -eq 512

# LINK86 looks for the module's .inp file when given [input].
# EXTRA reserves 600h paragraphs (24 KiB) for the 18 KiB format buffer.
dskmaint.inp: dskmaint.in Makefile
	cp $< $@

%maint.cmd %maint.map: $(OBJECTS) dskmaint.inp Makefile
	@$(LINK86) 'dskmaint[input]' > dskmaint-link.log 2>&1; result=$$?; cat dskmaint-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal|NO FILE' dskmaint-link.log
	$(CMDINFO) dskmaint.cmd

# CP/M bootstrap owner for DSKMAINT, DFORM and distribution images.
bootsect.bin loader.bin: %.bin: %.h86
	$(H862BIN) $< $@

bootsect.inc loader.inc dosbootx.inc: %.inc: %.bin
	$(BIN2ASM) -m -f $@ $<
	unix2dos $@

# Legacy 320K reserved track; stage lengths follow their source builds.
boottrack.bin: bootsect.bin loader.bin Makefile
	@test "$$(wc -c < bootsect.bin)" -le 510
	@test "$$(wc -c < loader.bin)" -le 1792
	dd if=/dev/zero bs=4096 count=1 | LC_ALL=C tr '\000' '\345' > $@.tmp
	dd if=bootsect.bin of=$@.tmp bs=1 seek=0 conv=notrunc 2>/dev/null
	printf '\001' | dd of=$@.tmp bs=1 seek=511 conv=notrunc 2>/dev/null
	dd if=loader.bin of=$@.tmp bs=1 seek=2304 conv=notrunc 2>/dev/null
	mv $@.tmp $@

KERNEL ?= ../../kernel/tests/work
test: all $(KERNEL)/os.img dskmaint.map squiddm2.sym squiddm3.sym
	@set -e; for f in $(TOOLS); do $(CMDINFO) $$f; done
	@$(CMDINFO) dskmaint.cmd | grep -q 'TYPE(03,EXTRA).*MIN([^)]*=24576)' || \
	  { echo "dskmaint.cmd: expected 24 KiB EXTRA minimum"; exit 1; }
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_copybuf.py $(RASM86) $(LINK86) $(EMU2); \
	python3 tests/test_check_formats.py; \
	for size in 360 720 1200 1440; do python3 tests/test_dskmaint_live.py --format $$size; done
