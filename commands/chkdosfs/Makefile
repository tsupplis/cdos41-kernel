# CHKDOSFS — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
PYTHON=python3
OBJECTS=chkdosfs.o fat.o check.o native.o os.o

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
all: chkdosfs.cmd

chkdosfs.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) chkdosfs.cmd

# Requires the local kernel and boot track; uses disposable images only.

KERNEL ?= ../../kernel/tests/work
test: all $(KERNEL)/os.img
	cmdinfo chkdosfs.cmd
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_parameters.py; \
	python3 tests/test_check.py; \
	python3 tests/test_safety.py; \
	python3 tests/test_contiguous.py; \
	python3 tests/test_directories.py; \
	python3 tests/test_reads.py; \
	python3 tests/test_reporting.py; \
	python3 tests/test_live.py; \
	python3 tests/test_live.py --fat16; \
	python3 tests/test_live.py --repair; \
	python3 tests/test_live.py --fat16 --repair; \
	python3 tests/test_live.py --recover; \
	python3 tests/test_live.py --fat16 --recover; \
	python3 tests/test_live.py --deleted; \
	python3 tests/test_live.py --contiguous; \
	python3 tests/test_live.py --fat16 --contiguous; \
	python3 tests/test_live.py --directories; \
	python3 tests/test_live.py --fat16 --directories; \
	python3 tests/test_live.py --recover --read-test; \
	python3 tests/test_live.py --fat16 --read-test; \
	python3 tests/test_live.py --fat16 --directories --read-test
