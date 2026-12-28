# SETUP — annotated assembly reconstruction.

ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
CMDINFO=cmdinfo

TOOLS=setup.cmd

.PHONY: all test clean
.DELETE_ON_ERROR:
all: $(TOOLS)

# Retain the 64 KiB DATA maximum for SETUP and its embedded HELP.
%.cmd: %.h86 Makefile
	$(GENCMD) $< 'data[x1000]'
	$(CMDINFO) $@

setup.h86: helpcode.lib helpdata.lib helpwork.lib

%.h86: %.a86 Makefile
	@$(ASM86) $< > $*.log 2>&1; \
	  result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'NUMBER OF ERRORS: +0' $*.log
	@test -s $@

clean:
	$(RM) -r tests/work
	rm -f *.cmd *.h86 *.lst *.sym *.obj *.log

test: all tests/groups.txt
	@report=$$(cmdinfo setup.cmd) && \
	    printf '%s\n' "$$report" | sed -n 's/.*TYPE(\([^)]*\)).*/\1/p' | diff tests/groups.txt -
