# CON — RASM86 / ASM86 build.
# all builds local outputs; test validates them; clean removes generated files.

.PHONY: clean all test
.DELETE_ON_ERROR:

all: sup.con rtm.con cio.con mem.con sysdat.con bdos.con xios.con
# Same installed cross-development tools as the CCP/M project.
ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd
CMDMOD=pcdev_cmdmod
CMDINFO=pcdev_cmdinfo
# Included files are local copies; no sibling repository participates.
LOCAL_INCLUDES=$(wildcard *.def *.lib *.fmt *.cod *.sup *.rtm *.cio *.mem *.bdo *.dat *.equ *.mac *.h *.lit *.dcl)
# Assemble absolute groups for GENCMD.
%.h86: %.a86 $(LOCAL_INCLUDES) Makefile
	@$(ASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'NUMBER OF ERRORS: +0' $*.log
# Assemble relocatable objects; retain the module-specific linker layout.
%.obj: %.a86 $(LOCAL_INCLUDES) Makefile
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log

%.con: %.h86 Makefile
	$(GENCMD) $<
	mv $*.cmd $@
	$(CMDINFO) $@
# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	rm -rf .xios
	rm -f *.obj *.h86 *.hex *.lst *.sym *.log *.con *.rsp *.cmd *.loc *.lnk *.mp? *.map

bdos.con: pcbdos.obj black.obj Makefile
	@$(LINK86) 'bdos.con=pcbdos,black[data[origin[0]]]' > bdos-link.log 2>&1; result=$$?; cat bdos-link.log; test $$result -eq 0
	@! grep -iE 'undefined|syntax error|unable' bdos-link.log
	$(CMDINFO) $@

# RASM86 resolves includes in its working directory. Stage each common
# include once and let each object own its remaining, disjoint inputs.
XIOS=.xios/xios
# Keep CIO and XIOS on the same console counts. RASM86 omits underscores.
$(XIOS)/consoles.inc: consoles.def Makefile
	mkdir -p $(@D)
	sed -e 's/num_vir_cons/numvircons/g' \
	    -e 's/num_serial_cons/numserialcons/g' \
	    -e 's/num_sys_cons/numsyscons/g' $< > $@

$(XIOS)/shared.inc: xios/shared.inc Makefile
	mkdir -p $(@D)
	cp $< $@

MODULES=core.obj console.obj devices.obj
$(addprefix $(XIOS)/,$(MODULES)): $(XIOS)/consoles.inc $(XIOS)/shared.inc

$(XIOS)/core.obj: xios/core.a86 xios/coreif.inc \
	xios/xsystem.lib xios/xservice.lib xios/xrtc.lib xios/xinit.lib
$(XIOS)/console.obj: xios/console.a86 xios/consif.inc \
	xios/xkey.lib xios/xinput.lib xios/xcon1.lib xios/xcon2.lib xios/egvideo.lib
$(XIOS)/devices.obj: xios/devices.a86 xios/devif.inc \
	xios/xdiskirq.lib xios/xdevice.lib xios/xaux.lib xios/xfloppy.lib xios/xhard.lib

# DOS tools can report an error with a successful host exit status.
XIOS_ERRORS=ERROR NO:|SYNTAX ERROR|UNDEFINED|UNRESOLVED|NO FILE|OVERFLOW|UNABLE
$(addprefix $(XIOS)/,$(MODULES)): Makefile
	cp $(filter xios/%,$^) $(@D)/
	$(RM) $@
	cd $(@D) && $(RASM86) $(@F:.obj=.a86) '$$LO' > $(@F:.obj=.log) 2>&1
	@! grep -iE '$(XIOS_ERRORS)' $(@:.obj=.log)
	grep -E 'Number of errors: +0\.' $(@:.obj=.log)
	test -s $@

# One LINK86 invocation produces all three files. Core comes first because
# its header and entry jumps have fixed offsets in the single loaded group.
.xios/%/linked.con .xios/%/linked.sym .xios/%/linked.map: \
	.xios/%/core.obj .xios/%/console.obj .xios/%/devices.obj Makefile
	cd $(@D) && $(RM) linked.con linked.sym linked.map
	cd $(@D) && $(LINK86) 'linked.con=core,console,devices[cod[ori[0]],dat[ori[0],max[0]],locals,map,hard8087]' > link.log 2>&1
	@! grep -iE '$(XIOS_ERRORS)' $(@D)/link.log
	cd $(@D) && test -s linked.con && test -s linked.sym && test -s linked.map

squid.sym: $(XIOS)/linked.sym
squid.map: $(XIOS)/linked.map
squid.sym squid.map:
	cp $< $<.tmp
	mv $<.tmp $@

# HARD8087 keeps the NDP instructions. XIOS probes for hardware itself,
# so clear the required-coprocessor flag in the published copy only.
xios.con: $(XIOS)/linked.con squid.sym squid.map
	cp $< $<.tmp
	$(CMDMOD) -f 5=0 $<.tmp
	$(CMDINFO) $<.tmp
	mv $<.tmp $@

test: all xios/abi.json tests/test_xios.py
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	python3 -B tests/test_xios.py --uart-buffers xios.con squid.sym squid.map; \
	python3 ../../tests/test_cursor.py; \
	set -e; for f in sup.con rtm.con cio.con mem.con sysdat.con bdos.con xios.con; do cmdinfo $$f; done; \
	python3 ../../tests/test_cdos41_rtc_date.py
