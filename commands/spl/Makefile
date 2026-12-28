# SPL — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
# Keep the stack space from the 5,120-byte resident build.
# LN raises MAX to MIN as it adds static DATA to the stack allowance.
LDFLAGS=-Wl,-S320 -Wl,-X32
TOOLS=spl.cmd
OBJECTS=splc.o native.o

# Aztec can return success after a warning. Check compiler, assembler and
# linker output while preserving diagnostics and tool failures.
define aztec
@echo "$(CC) $(1)"
@output=$$($(CC) $(1) 2>&1); status=$$?; \
 printf '%s\n' "$$output" | awk '{print} tolower($$0) ~ /(^|[ :])warning([ :]|$$)/ {warn=1} END {exit warn}'; \
 test $$? -eq 0 && test $$status -eq 0
endef

.PHONY: all test clean cbuild
.DELETE_ON_ERROR:
all: $(TOOLS)

splc.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 $(LDFLAGS) -o $@ $(OBJECTS))

spl.cmd: splc.cmd
	cp $< $@

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

cbuild: splc.cmd

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) $(TOOLS) splc.cmd

KERNEL ?= ../../kernel/tests/work
test: all $(KERNEL)/os.img $(KERNEL)/pce.cfg ../printmgr/printmgr.cmd ../dsp/dsp.cmd
	cmdinfo $(TOOLS)
	cmp spl.cmd splc.cmd
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_check.py; \
	python3 -B tests/test_live.py $(KERNEL)/os.img
