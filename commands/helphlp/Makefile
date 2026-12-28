# HELPHLP — indexed HELP database. Builds help.hlp from help.dat with the
# native HELP [C] indexer of ../help/help.cmd (run under emu2).

HELPCMD=../help/help.cmd

.PHONY: all test clean
.DELETE_ON_ERROR:

all: help.hlp

# Approved exception B12. HELPHLP may ask HELP to build a missing
# HELP.CMD for the native [C] indexer. HELP owns the executable.
$(HELPCMD):
	$(MAKE) -C ../help help.cmd

# Same native HELP [C] indexer and temporary-text workflow as CCP/M.
help.hlp: $(HELPCMD) help.dat Makefile
	@set -e; tmp=$$(mktemp -d); \
	trap 'rm -rf "$$tmp"' EXIT HUP INT TERM; \
	cp $(HELPCMD) "$$tmp/help.cmd"; \
	cp help.dat "$$tmp/help.dat"; \
	unix2dos "$$tmp/help.dat"; \
	(cd "$$tmp" && EMU2_CPM_VER=4.1 emu2 help.cmd '[C]'); \
	cp "$$tmp/help.hlp" $@
	@test -s $@

clean:
	$(RM) -r tests/work
	rm -f help.hlp

test: all
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 -B tests/test_help_style.py help.dat; \
	python3 tests/test_help.py
