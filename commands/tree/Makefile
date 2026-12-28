# TREE — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
OBJECTS=tree.o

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
all: tree.cmd

tree.cmd: $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

clean:
	$(RM) -r tests/work
	$(RM) $(OBJECTS) tree.cmd

KERNEL ?= ../../kernel/tests/work
ORDER ?= ../../tools/pack_floppy_order.py
CHDIR ?= ../chdir/chdir.cmd
test: all $(KERNEL)/os.img $(KERNEL)/pce.cfg $(CHDIR) $(ORDER) tests/groups.txt
	cmdinfo tree.cmd
	@report=$$(cmdinfo tree.cmd) && \
	    printf '%s\n' "$$report" | sed -n 's/.*TYPE(\([^)]*\)).*/\1/p' | diff tests/groups.txt -
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	cp ../../media/diskdefs tests/work/; \
	python3 -B $(ORDER) untwist $(KERNEL)/os.img tests/work/system.raw; \
	(cd tests/work && cpmcp -f ccpm86-320 system.raw ../../tree.cmd $(abspath $(CHDIR)) 0:); \
	python3 -B $(ORDER) twist tests/work/system.raw tests/work/os.img; \
	cp $(KERNEL)/pce.cfg tests/work/; \
	python3 -B tests/test_tree.py
