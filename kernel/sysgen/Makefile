# SYSGEN — standard and optional FIDD system images from the same components.
# GENCCPM response files select RSP inclusion; media uses ccpm.sys.

TOOLS=ccpm.sys ccpmfidd.sys
CONS=bdos.con cio.con mem.con rtm.con sup.con sysdat.con xios.con
RSPS=pin.rsp clock.rsp pctmp.rsp confid.rsp
GENCCPM=$(abspath ../../commands/genccpm/genccpm.cmd)

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS)

$(CONS): %.con: ../con/%.con
	cp $< $@

pin.rsp: ../rsp1/pin.rsp Makefile
	cp $< $@

clock.rsp: ../rsp2/clock.rsp Makefile
	cp $< $@

pctmp.rsp: ../rsp3/pctmp.rsp Makefile
	cp $< $@

confid.rsp: ../rsp3/confid.rsp Makefile
	cp $< $@

ccpm.sys: RESPONSE=genccpm.in
ccpm.sys: LOG=sysgen.log
ccpm.sys: genccpm.in

ccpmfidd.sys: RESPONSE=genfidd.in
ccpmfidd.sys: LOG=sysgen-fidd.log
ccpmfidd.sys: genfidd.in

# Stage only declared components. Each output has an isolated GENCCPM run:
# no stale RSP can leak in, and parallel builds cannot overwrite each other.
$(TOOLS): ../../commands/genccpm/genccpm.cmd Makefile $(CONS) $(RSPS)
	@tmp=$$(mktemp -d ./sysgen.XXXXXX); \
	trap 'rm -rf "$$tmp"' EXIT HUP INT TERM; \
	cp $(CONS) $(RSPS) "$$tmp/"; \
	(cd "$$tmp" && emu2 "$(GENCCPM)" < "$(abspath $(RESPONSE))") > $(LOG) 2>&1 && \
	test -s "$$tmp/ccpm.sys" && \
	cp "$$tmp/ccpm.sys" $@.tmp && \
	pcdev_cmdinfo $@.tmp && mv $@.tmp $@


# Remove generated outputs only; preserve sources and response files.
clean:
	$(RM) -r tests/work
	$(RM) $(CONS) $(RSPS) .confid-0 .confid-1 *.sys *.old *.tmp *.log

test: all
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 ../../tests/test_sysgen.py ccpm.sys --confid 0; \
	python3 ../../tests/test_sysgen.py ccpmfidd.sys --confid 1; \
	python3 ../../tests/test_sysgen_profiles.py
