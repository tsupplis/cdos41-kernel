# PRINTMGR — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
OBJECTS=spool.o spoolm.o sncheck.o native.o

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
all: printmgr.cmd

printmgr.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) printmgr.cmd

tests/work/packet.o: tests/packet.c Makefile $(wildcard *.h)
	mkdir -p tests/work
	$(call aztec,$(CFLAGS) -c -o $@ $<)

tests/work/packet.cmd: spool.o spoolm.o sncheck.o tests/work/packet.o
	$(call aztec,-target=cpm86 -o $@ $^)

test: all
	cmdinfo printmgr.cmd
	$(MAKE) tests/work/packet.cmd || { $(RM) -r tests/work; exit 1; }
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	cmdinfo tests/work/packet.cmd; \
	python3 tests/test_packets.py
