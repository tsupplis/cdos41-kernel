# PUTGET — ASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

CMDINFO=cmdinfo
ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
CMDMOD=cmdmod

TOOLS=put.cmd get.cmd rdr.cmd

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS)

# The TAIL flag belongs only to PUT, GET and RDR. A generic %.cmd rule
# would also relink prerequisites such as ../set/set.cmd during make test.
$(TOOLS): %.cmd: %.h86 Makefile
	$(GENCMD) $<
	$(CMDMOD) -f 1=1 $@
	$(CMDINFO) $@

# Assemble absolute groups for GENCMD.
%.h86: %.a86 putget.def putget.lib putget.dat dosredir.lib Makefile
	$(ASM86) $<

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	rm -f *.sys *.cmd *.obj *.h86 *.sym *.lst *.prn *.loc *.lnk *.mp?

KERNEL ?= ../../kernel/tests/work
ORDER ?= ../../tools/pack_floppy_order.py
GUEST_COMMANDS = ../batch/batch.cmd ../type/type.cmd ../show/show.cmd ../set/set.cmd ../era/era.cmd ../dir/dir.cmd

test: all $(KERNEL)/os.img $(KERNEL)/blank.raw $(ORDER) $(GUEST_COMMANDS) ../pip/pip4.cmd
	@set -e; for f in $(TOOLS); do $(CMDINFO) $$f; done
	@set -e; for file in $(TOOLS); do \
	    flags=$$(od -An -tu1 -j127 -N1 "$$file"); \
	    test $$((flags & 2)) -eq 2 || { echo "$$file: missing TAIL=KEEP"; exit 1; }; \
	done
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	cp ../../media/diskdefs tests/work/; \
	python3 -B $(ORDER) untwist $(KERNEL)/os.img tests/work/system.raw; \
	(cd tests/work && cpmcp -f ccpm86-320 system.raw $(abspath $(GUEST_COMMANDS)) 0:); \
	(cd tests/work && cpmchattr -f ccpm86-320 system.raw s 0:BATCH.CMD); \
	(cd tests/work && cpmcp -f ccpm86-320 system.raw $(abspath ../pip/pip4.cmd) 0:PIP.CMD); \
	python3 -B $(ORDER) twist tests/work/system.raw tests/work/os.img; \
	cp $(KERNEL)/blank.raw tests/work/tools.raw; \
	(cd tests/work && cpmcp -f ccpm86-320 tools.raw $(abspath put.cmd get.cmd rdr.cmd) 0:); \
	python3 -B $(ORDER) twist tests/work/tools.raw tests/work/data.img; \
	python3 tests/test_redirection.py; \
	python3 tests/test_dos_redirection.py
