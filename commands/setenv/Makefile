# SETENV — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
# Reserve a 1 KiB stack for SETENV.
# LN raises MAX to MIN as it adds static DATA to the stack allowance.
LDFLAGS=-Wl,-S400 -Wl,-X40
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
 test $$? -eq 0 && test $$status -eq 0
endef

.PHONY: all test clean
.DELETE_ON_ERROR:
all: setenv.cmd

setenv.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 $(LDFLAGS) -o $@ $(OBJECTS))
	$(CMDMOD) -f 1=1 $@

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) setenv.cmd

KERNEL ?= ../../kernel/tests/work
test: all $(KERNEL)/os.img
	cmdinfo setenv.cmd
	@set -e; for file in setenv.cmd; do \
	    flags=$$(od -An -tu1 -j127 -N1 "$$file"); \
	    test $$((flags & 2)) -eq 2 || { echo "$$file: missing TAIL=KEEP"; exit 1; }; \
	done
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	$(HOSTCC) -I. -std=c89 -Wall -Wextra -Werror setenv.c env.c tests/hostcheck.c -o tests/work/hostcheck; \
	tests/work/hostcheck; \
	python3 tests/test_setenv.py
