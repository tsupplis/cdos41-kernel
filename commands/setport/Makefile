# SETPORT — annotated CDOS 4.1 assembly reconstruction.

ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
CMDINFO=cmdinfo
PYTHON=python3

TOOLS=setport.cmd

.PHONY: all check clean
.DELETE_ON_ERROR:
all: $(TOOLS)

# Generate absolute groups, compact GENCMD's empty EXTRA descriptor, and append
# the documented relocation record. No code/data payload is patched.
%.cmd: %.h86 Makefile header.py
	$(GENCMD) $<
	$(PYTHON) header.py $@
	$(CMDINFO) $@

setport.h86: helpcode.lib helpdata.lib helpwork.lib

%.h86: %.a86 Makefile
	@$(ASM86) $< > $*.log 2>&1; \
	  result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'NUMBER OF ERRORS: +0' $*.log
	@test -s $@

check: all
	$(CMDINFO) setport.cmd

clean:
	rm -f *.cmd *.h86 *.lst *.sym *.obj *.log
