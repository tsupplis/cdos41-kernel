# DFORM — CDOS native floppy formatter.
# all builds the declared tools; check validates them; clean removes generated files.

CMDINFO=cmdinfo
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd
BIN2ASM=bin2asm

TOOLS=dform.cmd
INCS=bootsect.inc loader.inc fatboot.inc
.PHONY: all check clean
.DELETE_ON_ERROR:
all: $(TOOLS) fatboot.bin
bootsect.inc loader.inc: %.inc: ../dskmaint/%.bin
	$(BIN2ASM) -m -f $@ $<
	unix2dos $@
# Let DSKMAINT check its inputs on every build. Consumers track the binary timestamps.
.PHONY: FORCE
FORCE:

../dskmaint/bootsect.bin ../dskmaint/loader.bin ../dskmaint/dosbootx.bin: FORCE
	$(MAKE) -C ../dskmaint $(@F)

# Both formatters use the same header-aware floppy bootstrap.
fatboot.bin: ../dskmaint/dosbootx.bin Makefile
	cp $< $@

# bin2asm is already provided on PATH; labels belong to the including file.
%.inc: %.bin
	$(BIN2ASM) -m -f $@ $<
	unix2dos $@

dform.obj: dform.a86 ccpmio.a86 fat12.a86 $(INCS) Makefile
	unix2dos $<
	rm -f $@
	@$(RASM86) $< $$ pz sz > dform.log 2>&1; cat dform.log
	@grep -qE 'Number of errors: +0\.' dform.log || { rm -f $@; exit 1; }

# Reserve 32 KiB at buffer_space in the combined CODE group.
dform.cmd: dform.obj Makefile
	$(LINK86) dform '[$$sz,cod[ori[0],add[800]],dat[ori[0],max[0]]]'
	$(CMDINFO) $@

check: all
	$(CMDINFO) dform.cmd
	@test "$$(wc -c < fatboot.bin)" -eq 512
	cmp fatboot.bin ../dskmaint/dosbootx.bin
clean:
	$(RM) *.cmd *.obj *.log *.bin *.inc *.sym *.lst *.h86
