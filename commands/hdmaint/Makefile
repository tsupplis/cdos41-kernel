# HDMAINT — RASM86 / ASM86 build.
# all builds local outputs; test validates them; clean removes generated files.
# The recovered flat LBDOS and loader bundle rebuild the OEM command.

CMDINFO=pcdev_cmdinfo
ASM86=cpm86_asm86
GENCMD=cpm86_gencmd
DOSCAT=doscat
RASM86=pcdev_rasm86
LINK86=pcdev_linkcmd

TOOLS=hdmaint.cmd
OBJECTS=lbdos3.obj

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(TOOLS)

LOCAL_INCLUDES=$(wildcard *.a86 *.lib *.equ *.dat *.def *.h *.dcl)
$(OBJECTS): $(LOCAL_INCLUDES) Makefile

# Assemble relocatable objects; retain the module-specific linker layout.
%.obj: %.a86 Makefile $(wildcard *.lib *.equ *.def *.inc)
	@$(RASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'Number of errors: +0\.' $*.log

# Assemble absolute groups for GENCMD.
%.h86: %.a86 $(LOCAL_INCLUDES) Makefile
	@$(ASM86) $< > $*.log 2>&1; result=$$?; cat $*.log; test $$result -eq 0
	@grep -qiE 'NUMBER OF ERRORS: +0' $*.log

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	rm -f *.sys *.loc *.cmd *.obj *.h86 *.hex *.sym *.lin *.lst *.prn *.log
	rm -f *.mp? *.lnk *.map *.exe *.com *.bin *.raw

# H70 has exactly CODE, DATA and EXTRA. Check their combined file
# length against the space after the 128-byte CMD header.
hdmaint.cmd: h70.raw loaders.bin Makefile
	$(CMDINFO) $< > h70hdr.log
	test "$$(grep -c ' HDR(' h70hdr.log)" -eq 3
	lengths=$$(sed -n 's/.* LEN(\([0-9]*\)).*/\1/p' h70hdr.log | paste -s -d + -); \
	test "$$(printf '128+%s\n' "$$lengths" | bc)" -le "$$(wc -c < $<)"
	LC_ALL=C strings -a -t d $< > markers.log
	start=$$(sed -n 's/^ *\([0-9]*\) XTLBL DEFAULT FILE GOES HERE.*/\1/p' markers.log); \
	end=$$(sed -n 's|^ *\([0-9]*\) CPM/DOS SYSTEM TRACKS SHOULD HAVE ENDED BY NOW!.*|\1|p' markers.log); \
	test -n "$$start" && test -n "$$end" && test "$$end" -eq "$$((start + 11392))" || \
	    { echo "$<: missing or misplaced loader markers"; exit 1; }; \
	cp $< $@ && dd if=loaders.bin of=$@ bs=1 seek="$$start" conv=notrunc
	$(CMDINFO) $@

check_size = test "$$(wc -c < $(1))" -eq $(2) || { echo "$(1): expected $(2) bytes"; exit 1; }

# Both sectors have 128 trailing zero bytes from GENCMD.
primary.bin: pcboot1.bin Makefile
	$(call check_size,$<,640)
	dd if=$< bs=512 skip=1 | LC_ALL=C tr -d '\000' | cmp - /dev/null
	dd if=$< of=$@ bs=512 count=1

second.bin: cpmboot2.bin Makefile
	$(call check_size,$<,640)
	dd if=$< bs=512 skip=1 | LC_ALL=C tr -d '\000' | cmp - /dev/null
	dd if=$< of=$@ bs=512 count=1

# The FAT secondary starts at 7C00h and retains its 128-byte trailer.
# Pad the tertiary stage to its 2 KiB slot in hddseg2.lib.
fatboot.bin: pcboot2.bin pcboot3.bin Makefile
	$(call check_size,pcboot2.bin,32384)
	$(call check_size,pcboot3.bin,1280)
	dd if=pcboot2.bin bs=31744 count=1 | LC_ALL=C tr -d '\000' | cmp - /dev/null
	dd if=pcboot2.bin bs=31744 skip=1 > $@
	dd if=pcboot3.bin bs=2048 count=1 conv=sync >> $@
	$(call check_size,$@,2688)

# The 8 KiB CP/M track starts with two copies of the secondary sector.
loaders.bin: primary.bin second.bin hsetup.bin label.bin cpmlod.bin fatboot.bin Makefile
	cat primary.bin second.bin second.bin hsetup.bin label.bin cpmlod.bin > $@
	$(call check_size,$@,8704)
	cat fatboot.bin >> $@
	$(call check_size,$@,11392)

# GENCMD/LINK86 force .CMD filenames; rename them within each recipe.
pcboot1.bin cpmboot2.bin hsetup.bin label.bin cpmlod.bin: %.bin: %.h86 Makefile
	$(GENCMD) $< 8080 nhead
	mv $*.cmd $@

pcboot2.bin: pcboot2.h86 Makefile
	$(GENCMD) $< nhead 'code[b7c0]'
	mv pcboot2.cmd $@

# DOSCAT strips CP/M text padding. GENCMD accepts both H86 end records.
cpmlod.h86: lbdos.h86 cpmboot3.h86 Makefile
	$(DOSCAT) $(filter %.h86,$^) > $@

h70.raw: h70.h86 Makefile
	$(GENCMD) $< 'data[m800]' 'extra[m800]'
	mv h70.cmd $@
	$(CMDINFO) $@

lbdos3.raw: lbdos3.obj Makefile
	@$(LINK86) 'lbdos3=lbdos3[data[ori[0],max[0]]]' > lbdos3-link.log 2>&1; result=$$?; cat lbdos3-link.log; test $$result -eq 0
	@! grep -qiE 'undefined|unresolved|syntax error|unable|fatal' lbdos3-link.log
	mv lbdos3.cmd $@
	$(CMDINFO) $@

# Check the FAT stage size before it is embedded.
pcboot3.bin: pcboot3.h86 Makefile
	$(GENCMD) $< nhead 8080
	mv pcboot3.cmd $@

test: all tests/groups.txt pcboot3.bin
	$(CMDINFO) hdmaint.cmd
	@set -- *.cmd; test "$$*" = "hdmaint.cmd" || { echo "Expected only hdmaint.cmd, found $$*"; exit 1; }
	@$(call check_size,pcboot3.bin,1280)
	@set -e; for file in $(TOOLS); do \
	    report=$$($(CMDINFO) "$$file"); \
	    printf '%s\n' "$$report" | sed -n 's/.*TYPE(\([^)]*\)).*/\1/p' | diff tests/groups.txt -; \
	done
