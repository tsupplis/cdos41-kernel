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

.PHONY: all check clean
.DELETE_ON_ERROR:
all: printmgr.cmd

printmgr.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

check: all
	cmdinfo printmgr.cmd

clean:
	$(RM) $(OBJECTS) printmgr.cmd packet.o packet.cmd

.PHONY: check-packets
check: check-packets
check-packets: packet.cmd
	python3 test/packets.py

packet.o: test/packet.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

packet.cmd: spool.o spoolm.o sncheck.o packet.o
	$(call aztec,-target=cpm86 -o $@ $^)
