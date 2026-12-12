# SETENV — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
HOSTCC=cc
PYTHON=python3
CMDMOD=cmdmod
OBJECTS=setenv.o env.o native.o

# Aztec can return success after a warning. Check compiler, assembler and
# linker output while preserving diagnostics and tool failures.
define aztec
@echo "$(CC) $(1)"
@output=$$($(CC) $(1) 2>&1); status=$$?; \
 printf '%s\n' "$$output" | awk '{print} tolower($$0) ~ /(^|[ :])warning([ :]|$$)/ {warn=1} END {exit warn}'; \
 test $$? -eq 0 && test $$status -eq 0$(if $(2), && printf '%s\n' "$$output" | $(2))
endef

.PHONY: all check clean
.DELETE_ON_ERROR:
all: setenv.cmd

setenv.cmd: $(OBJECTS) cmdsize.py
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS),$(PYTHON) cmdsize.py $(CMDMOD) $@)
	$(CMDMOD) -f 1=1 $@

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

check: all hostcheck
	cmdinfo setenv.cmd
	@$(PYTHON) -c "from pathlib import Path; assert Path('setenv.cmd').read_bytes()[127] & 2, 'Expected TAIL=KEEP'"
	./hostcheck

hostcheck: setenv.c env.c setenv.h hostcheck.c Makefile
	$(HOSTCC) -std=c89 -Wall -Wextra -Werror setenv.c env.c hostcheck.c -o $@

clean:
	$(RM) $(OBJECTS) setenv.cmd hostcheck
