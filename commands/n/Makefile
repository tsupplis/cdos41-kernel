# N — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
OBJECTS=n.o nsave.o nvers.o

# The 20 KiB message catalogue shares DATA with the heap and stack.
# Aztec -S adds bytes to the static allocation (12B0h + 6D50h = 32 KiB).
N_LDFLAGS=-Wl,-S6d50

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
all: n.cmd

n.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 $(N_LDFLAGS) -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) n.cmd

tests/work/nkey.o: tests/nkey.c Makefile $(wildcard *.h)
	mkdir -p tests/work
	$(call aztec,$(CFLAGS) -c -o $@ $<)

tests/work/nkey.cmd: nsave.o tests/work/nkey.o
	$(call aztec,-target=cpm86 -o $@ $^)

tests/work/nprobe.o: tests/nprobe.c Makefile $(wildcard *.h)
	mkdir -p tests/work
	$(call aztec,$(CFLAGS) -c -o $@ $<)

tests/work/nprobe.cmd:  tests/work/nprobe.o
	$(call aztec,-target=cpm86 -o $@ $^)

test: all
	cmdinfo n.cmd
	@cmdinfo n.cmd | grep -q 'TYPE(02,DATA).*MIN([^)]*=32768)' || \
	  { echo "n.cmd: expected 32 KiB DATA minimum"; exit 1; }
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	$(MAKE) tests/work/nkey.cmd tests/work/nprobe.cmd; \
	cmdinfo tests/work/nkey.cmd; \
	cmdinfo tests/work/nprobe.cmd
