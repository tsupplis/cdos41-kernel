# REDOS - assemble Intel HEX and package a flat DOS COM as in REDOS.SUB.
ASM86=cpm86_asm86
GENCMD=cpm86_gencmd

.PHONY: all test clean
.DELETE_ON_ERROR:

all: redos.com

redos.h86: redos.a86 Makefile
	@$(ASM86) $< '$$fi' > redos.log 2>&1; result=$$?; cat redos.log; test $$result -eq 0
	@grep -qiE 'NUMBER OF ERRORS: +0' redos.log

redos.com: redos.h86 Makefile
	$(GENCMD) $< nhead 8080 'code[b10]'
	mv redos.cmd $@

clean:
	$(RM) -r tests/work
	$(RM) redos.com redos.cmd redos.h86 redos.log redos.lst redos.sym

test: all tests/header.txt
	od -An -tx1 -N1 redos.com | tr -d ' ' | sed '/^$$/d' | diff tests/header.txt -
