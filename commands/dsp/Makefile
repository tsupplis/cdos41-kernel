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

.PHONY: all check clean
.DELETE_ON_ERROR:
all: $(TOOLS)

$(TOOLS): $(OBJECTS)
	$(call aztec,-target=cpm86 $(LDFLAGS) -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

check: all
	cmdinfo $(TOOLS)

clean:
	$(RM) $(OBJECTS) $(TOOLS) output.o output.cmd

# Link the production despooler to a deterministic queue and printer.
check: check-output
.PHONY: check-output
check-output: output.cmd
	@out=$$(emu2 ./output.cmd) && printf '%s\n' "$$out" && printf '%s\n' "$$out" | grep -q 'PASS: 16 printer copies'

output.o: test/output.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

output.cmd: dsp.o dspm.o output.o
	$(call aztec,-target=cpm86 $(LDFLAGS) -o $@ $^)
