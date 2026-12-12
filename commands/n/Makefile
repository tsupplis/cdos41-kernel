# N — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
OBJECTS=n.o nsave.o nvers.o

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
all: n.cmd

n.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

nkey.cmd: nkey.o nsave.o
	$(call aztec,-target=cpm86 -o $@ $^)

nprobe.cmd: nprobe.o
	$(call aztec,-target=cpm86 -o $@ $^)

check: all nkey.cmd nprobe.cmd
	cmdinfo n.cmd
	cmdinfo nkey.cmd
	cmdinfo nprobe.cmd

clean:
	$(RM) $(OBJECTS) nkey.o nprobe.o n.cmd nkey.cmd nprobe.cmd
