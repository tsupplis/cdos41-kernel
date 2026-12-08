# SETPORT — annotated CDOS 4.1 assembly reconstruction.

ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
CMDINFO=cmdinfo
PYTHON=python3

TOOLS=setport.cmd
HELP_DIR=../function/shared
HELP_SHARED=$(addprefix $(HELP_DIR)/,helpcode.lib helpdata.lib helpwork.lib)

.PHONY: all check clean
.DELETE_ON_ERROR:
all: $(TOOLS)

# Generate absolute groups, compact GENCMD's empty EXTRA descriptor, and append
# the documented relocation record. No code/data payload is patched.
%.cmd: %.h86 Makefile header.py
	$(GENCMD) $<
	$(PYTHON) header.py $@
	$(CMDINFO) $@

setport.h86: $(HELP_SHARED)

%.h86: %.a86 Makefile
	@EMU2_DRIVE_E="$(abspath $(HELP_DIR))" $(ASM86) $< > $*.log 2>&1; \
	  result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'NUMBER OF ERRORS: +0' $*.log
	@test -s $@

check: all
	$(CMDINFO) setport.cmd

clean:
	rm -f *.cmd *.h86 *.lst *.sym *.obj *.log
