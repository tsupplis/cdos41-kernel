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

.PHONY: all check clean check-c check-live
.DELETE_ON_ERROR:
all: chkdosfs.cmd

chkdosfs.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

check: all check-c
	$(PYTHON) test/parameters.py
	cmdinfo chkdosfs.cmd

clean:
	$(RM) $(OBJECTS) chkdosfs.cmd

check-c: all
	$(PYTHON) test/check.py
	$(PYTHON) test/safety.py
	$(PYTHON) test/contiguous.py
	$(PYTHON) test/directories.py
	$(PYTHON) test/reads.py
	$(PYTHON) test/reporting.py

# Requires the local kernel and boot track; uses disposable images only.
check-live: all
	$(PYTHON) test/live.py
	$(PYTHON) test/live.py --fat16
	$(PYTHON) test/live.py --repair
	$(PYTHON) test/live.py --fat16 --repair
	$(PYTHON) test/live.py --recover
	$(PYTHON) test/live.py --fat16 --recover
	$(PYTHON) test/live.py --deleted
	$(PYTHON) test/live.py --contiguous
	$(PYTHON) test/live.py --fat16 --contiguous
	$(PYTHON) test/live.py --directories
	$(PYTHON) test/live.py --fat16 --directories
	$(PYTHON) test/live.py --recover --read-test
	$(PYTHON) test/live.py --fat16 --read-test
	$(PYTHON) test/live.py --fat16 --directories --read-test
