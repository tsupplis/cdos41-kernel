# DATETIME — RASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

RASM86=pcdev_rasm86
LINK86=pcdev_linkexe
PYTHON=python3

TOOLS=date.exe time.exe
OBJECTS=pcdate.obj pctime.obj

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS)

LOCAL_INCLUDES=$(wildcard *.a86 *.lib *.equ *.dat *.def *.h *.dcl)
$(OBJECTS): $(LOCAL_INCLUDES) Makefile

# Assemble relocatable objects; retain the module-specific linker layout.
%.obj: %.a86 Makefile $(wildcard *.lib *.equ *.def *.inc)
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log
	@test -s $@

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	$(RM) *.sys *.loc *.cmd *.obj *.h86 *.hex *.sym *.lin *.lst *.prn *.log
	$(RM) *.mp? *.lnk *.map *.exe *.com

date.exe: pcdate.obj Makefile
	@$(LINK86) 'date=pcdate[nop]' > date-link.log 2>&1; result=$$?; cat date-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' date-link.log
	@test -s $@
	@test "$$(od -An -tx1 -N2 $@ | tr -d ' \n')" = 4d5a

# Exercise the linked DOS image with a synthetic clock interface.

time.exe: pctime.obj Makefile
	@$(LINK86) 'time=pctime[nop]' > time-link.log 2>&1; result=$$?; cat time-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' time-link.log
	@test -s $@
	@test "$$(od -An -tx1 -N2 $@ | tr -d ' \n')" = 4d5a

test: all tests/header.txt
	@for f in $(TOOLS); do test -s "$$f" || { echo "error: $$f is missing or empty" >&2; exit 1; }; done
	@set -e; for file in date.exe time.exe; do \
	    od -An -tx1 -N2 "$$file" | tr -d ' ' | sed '/^$$/d' | diff tests/header.txt -; \
	    mkdir -p tests/work; trap '$(RM) -r tests/work' EXIT; \
	    od -An -v -tu1 "$$file" > tests/work/bytes; \
	    sum=0; shiftbits=0; while read -r line; do for byte in $$line; do \
	        sum=$$(((sum + (byte << shiftbits)) & 65535)); shiftbits=$$((8 - shiftbits)); \
	    done; done < tests/work/bytes; \
	    test "$$sum" -eq 0 && test "$$shiftbits" -eq 0 || { echo "$$file: invalid LINK86 checksum"; exit 1; }; \
	done
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 tests/test_date.py; \
	python3 tests/test_time.py
