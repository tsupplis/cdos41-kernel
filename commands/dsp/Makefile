# DSP — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
# Keep the stack space from the 3,136-byte resident build.
# LN raises MAX to MIN as it adds static DATA to the stack allowance.
LDFLAGS=-Wl,-S590 -Wl,-X59
TOOLS=dsp.cmd
OBJECTS=dsp.o dspm.o native.o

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
all: $(TOOLS)

$(TOOLS): $(OBJECTS)
	$(call aztec,-target=cpm86 $(LDFLAGS) -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) $(TOOLS)

# Link the production despooler to a deterministic queue and printer.

tests/work/output.o: tests/output.c Makefile $(wildcard *.h)
	mkdir -p tests/work
	$(call aztec,$(CFLAGS) -c -o $@ $<)

tests/work/output.cmd: dsp.o dspm.o tests/work/output.o
	$(call aztec,-target=cpm86 $(LDFLAGS) -o $@ $^)

test: all
	cmdinfo $(TOOLS)
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	$(MAKE) tests/work/output.cmd; \
	cmdinfo tests/work/output.cmd; \
	emu2 tests/work/output.cmd > tests/work/result.txt; \
	grep -F 'PASS: 16 printer copies' tests/work/result.txt
