# GENCCPM — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
OBJECTS=genc1.o genc2.o genc3.o genc4.o genc5.o genc6.o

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
all: genccpm.cmd

genccpm.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) genccpm.cmd

test: all tests/missing.txt
	cmdinfo genccpm.cmd
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	(cd tests/work && emu2 ../../genccpm.cmd </dev/null > report 2>&1); \
	tr -d '\r' < tests/work/report | sed 's/ *$$//; /^$$/d' | diff tests/missing.txt -; \
	test ! -e tests/work/ccpm.sys; \
	echo "GENCCPM passed (seven missing modules, no CCPM.SYS)"
