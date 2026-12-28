# Build the ten distribution disks from local components and reference files.
# test verifies the packaged images without booting them.

PYTHON ?= python3
FORMAT=ccpm86-320
TWIST=$(PYTHON) ../tools/pack_floppy_order.py
CPMCP=cpmcp -f $(FORMAT)
SMALL_IMAGES = cdos86.img cdostools.img cdosdev.img cdosmaint.img cdosmenu.img cdosdos.img cdosextras.img cdosadmin.img
LARGE_IMAGES = cdos86-1440.img cdosdev-1440.img
IMAGES = $(SMALL_IMAGES) $(LARGE_IMAGES)
PIP=../commands/pip/pip4.cmd

SYSTEM_COMMANDS = ../commands/ver/ver.cmd ../commands/batch/batch.cmd ../commands/era/era.cmd \
    ../commands/chdir/chdir.cmd ../commands/mkdir/mkdir.cmd ../commands/rmdir/rmdir.cmd \
    ../commands/era/eraq.cmd ../commands/ren/ren.cmd ../commands/date/date.cmd \
    ../commands/sdir/sdir.cmd ../commands/show/show.cmd ../commands/set/set.cmd \
    ../commands/type/type.cmd ../commands/dir/dir.cmd \
    ../commands/ed/ed.cmd ../commands/rename/ren.exe ../commands/stop/stop.cmd

# Development tools are kept separate from day-to-day utilities.
DEV_COMMANDS = ../commands/asm80/asm80.cmd ../commands/asm86/asm86.cmd \
    ../commands/ddt86/ddt86.cmd ../commands/gencmd/gencmd.cmd \
    ../commands/hexcom/hexcom.cmd ../commands/genccpm/genccpm.cmd \
    ../commands/genldr/genldr.cmd ../commands/ed/ed.cmd ../commands/submit/submit.cmd

RUNZ80 = ../commands/runz80/runz80.cmd

TOOLS_COMMANDS = $(RUNZ80) ../commands/run80/run80.cmd ../commands/submit/submit.cmd ../commands/tree/tree.cmd ../commands/echo/echo.cmd \
    ../commands/putget/put.cmd ../commands/putget/get.cmd ../commands/putget/rdr.cmd \
    ../commands/era/era.cmd \
    ../commands/help/help.cmd ../commands/helphlp/help.hlp ../commands/systat/systat.cmd \
    ../commands/chset/chset.cmd ../commands/window/window.cmd ../commands/window/wmenu.cmd

MAINT_COMMANDS = ../commands/sysdisk/sysdisk.cmd ../commands/era/era.cmd \
    ../commands/dskmaint/dskmaint.cmd ../commands/dform/dform.cmd ../commands/hdmaint/hdmaint.cmd \
    ../commands/initdir/initdir.cmd

MENU_COMMANDS = ../commands/spl/spl.cmd ../commands/print/print.cmd ../commands/dredix/dredix.cmd ../commands/copymenu/copymenu.cmd ../commands/editmenu/editmenu.cmd \
    ../commands/printmgr/printmgr.cmd ../commands/dsp/dsp.cmd ../base/term.dat \
    ../base/menu.dat ../base/fdmenu.dat ../base/hdmenu.dat \
    ../base/index.dsp ../commands/dredix/help.edx \
    ../commands/dredix/lsn.edx ../base/keys.pfk ../base/carddeck.bat \
    ../base/clear.bat \
    ../base/user.txt

DOS_COMMANDS = ../commands/loadccpm/loadccpm.com ../commands/setenv/setenv.cmd ../commands/batch/batch.cmd ../commands/era/era.cmd \
    ../commands/copy/copy.exe ../commands/datetime/date.exe ../commands/erase/erase.exe \
    ../commands/path/path.cmd ../commands/datetime/time.exe ../commands/rename/ren.exe \
    ../commands/redos/redos.com ../commands/chkdosfs/chkdosfs.cmd

EXTRAS_COMMANDS = ../extra/back.cmd ../extra/rest.cmd ../extra/brinst.cmd \
    ../extra/cardfile.cmd ../extra/cardfile.dis ../extra/cardfile.trm ../extra/control.br ../extra/drtalk.exe \
    ../extra/drtalk.def ../extra/drtalk.dir ../extra/drtalk.key

ADMIN_COMMANDS = ../commands/function/function.cmd ../commands/disk/dcopy.cmd ../commands/disk/dcomp.cmd \
    ../commands/n/n.cmd ../base/national.msg \
    ../commands/setport/setport.cmd ../commands/setup/setup.cmd \
    ../commands/stop/stop.cmd \
    ../commands/chkcpmfs/chkcpmfs.cmd ../commands/fm/fm.cmd ../extra/fm.cfg ../base/term.dat

.PHONY: all test clean
.DELETE_ON_ERROR:

all: $(IMAGES)

# Format one empty image per geometry. Each disk recipe populates its own copy.
BOOT = ../commands/dskmaint/bootsect.bin
LOADER = ../commands/dskmaint/loader.bin
PACK = $(PYTHON) -B ../tools/pack_media.py
MEDIA_INPUTS = Makefile diskdefs ../tools/pack_media.py $(BOOT) $(LOADER)

blank320.tmp: $(MEDIA_INPUTS) ../tools/pack_floppy_320.py
	$(PACK) blank $@ --size 320
	mkfs.cpm -f ccpm86-320 $@
	$(PYTHON) -B ../tools/pack_floppy_320.py $@ --formatted --format ccpm86-320 \
	    --boot $(BOOT) --loader $(LOADER)

blank1440.tmp: blank%.tmp: $(MEDIA_INPUTS)
	$(PACK) blank $@ --size $*
	mkfs.cpm -f cpm86-$* $@
	$(PACK) install $@ --size $* --boot $(BOOT) --loader $(LOADER)

# Commands/kernel are built by the project root; these rules package outputs.

cdos86.img: blank320.tmp ../tools/pack_floppy_order.py ../kernel/sysgen/ccpm.sys $(SYSTEM_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp ../kernel/sysgen/ccpm.sys $(SYSTEM_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmchattr -f $(FORMAT) $@.logical.tmp s 0:BATCH.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

cdostools.img: blank320.tmp ../tools/pack_floppy_order.py $(TOOLS_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp $(TOOLS_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

cdosdev.img: blank320.tmp ../tools/pack_floppy_order.py $(DEV_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp $(DEV_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

cdosmaint.img: blank320.tmp ../tools/pack_floppy_order.py ../kernel/sysgen/ccpm.sys $(MAINT_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp ../kernel/sysgen/ccpm.sys $(MAINT_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmchattr -f $(FORMAT) $@.logical.tmp s 0:BATCH.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

cdosmenu.img: blank320.tmp ../tools/pack_floppy_order.py $(MENU_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp $(MENU_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

cdosdos.img: blank320.tmp ../tools/pack_floppy_order.py $(DOS_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp $(DOS_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmchattr -f $(FORMAT) $@.logical.tmp s 0:BATCH.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

cdosextras.img: blank320.tmp ../tools/pack_floppy_order.py $(EXTRAS_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp $(EXTRAS_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

cdosadmin.img: blank320.tmp ../tools/pack_floppy_order.py $(ADMIN_COMMANDS) $(PIP) Makefile
	cp blank320.tmp $@.logical.tmp
	$(CPMCP) $@.logical.tmp $(ADMIN_COMMANDS) 0:
	$(CPMCP) $@.logical.tmp $(PIP) 0:PIP.CMD
	cpmls -F -f $(FORMAT) $@.logical.tmp '0:*.*'
	$(TWIST) twist $@.logical.tmp $@.tmp
	mv $@.tmp $@
	$(RM) $@.logical.tmp

# Keep all regular tools except EDITMENU; legacy extras remain on cdosextras.
LARGE_MENU_COMMANDS = ../commands/spl/spl.cmd ../commands/print/print.cmd \
    ../commands/dredix/dredix.cmd ../commands/copymenu/copymenu.cmd \
    ../commands/printmgr/printmgr.cmd ../commands/dsp/dsp.cmd ../base/term.dat \
    ../base/menu.dat ../base/fdmenu.dat ../base/hdmenu.dat ../base/index.dsp \
    ../commands/dredix/help.edx ../commands/dredix/lsn.edx ../base/keys.pfk \
    ../base/carddeck.bat ../base/clear.bat ../base/user.txt
LARGE_COMMANDS = ../commands/batch/batch.cmd ../commands/era/era.cmd ../commands/chdir/chdir.cmd \
    ../commands/mkdir/mkdir.cmd ../commands/rmdir/rmdir.cmd ../commands/era/eraq.cmd \
    ../commands/ren/ren.cmd ../commands/date/date.cmd ../commands/sdir/sdir.cmd \
    ../commands/show/show.cmd ../commands/set/set.cmd ../commands/type/type.cmd \
    ../commands/dir/dir.cmd ../commands/ed/ed.cmd ../commands/rename/ren.exe \
    ../commands/stop/stop.cmd ../commands/asm80/asm80.cmd ../commands/asm86/asm86.cmd \
    ../commands/ddt86/ddt86.cmd ../commands/gencmd/gencmd.cmd ../commands/hexcom/hexcom.cmd \
    ../commands/genccpm/genccpm.cmd ../commands/genldr/genldr.cmd ../commands/submit/submit.cmd \
    ../commands/tree/tree.cmd ../commands/echo/echo.cmd ../commands/putget/put.cmd \
    ../commands/putget/get.cmd ../commands/putget/rdr.cmd ../commands/help/help.cmd \
    ../commands/helphlp/help.hlp ../commands/systat/systat.cmd ../commands/chset/chset.cmd \
    ../commands/window/window.cmd ../commands/window/wmenu.cmd ../commands/sysdisk/sysdisk.cmd \
    ../commands/dskmaint/dskmaint.cmd ../commands/dform/dform.cmd ../commands/hdmaint/hdmaint.cmd \
    ../commands/initdir/initdir.cmd ../commands/loadccpm/loadccpm.com ../commands/setenv/setenv.cmd \
    ../commands/copy/copy.exe ../commands/datetime/date.exe ../commands/erase/erase.exe \
    ../commands/path/path.cmd ../commands/datetime/time.exe ../commands/redos/redos.com \
    ../commands/chkdosfs/chkdosfs.cmd ../commands/function/function.cmd ../commands/disk/dcopy.cmd \
    ../commands/disk/dcomp.cmd ../commands/n/n.cmd ../base/national.msg \
    ../commands/setport/setport.cmd ../commands/setup/setup.cmd ../commands/chkcpmfs/chkcpmfs.cmd \
    ../commands/run80/run80.cmd ../commands/fm/fm.cmd ../extra/fm.cfg ../base/term.dat \
    ../commands/spl/spl.cmd ../commands/print/print.cmd ../commands/dredix/dredix.cmd \
    ../commands/copymenu/copymenu.cmd ../commands/printmgr/printmgr.cmd ../commands/dsp/dsp.cmd \
    ../base/menu.dat ../base/fdmenu.dat ../base/hdmenu.dat \
    ../base/index.dsp ../commands/dredix/help.edx ../commands/dredix/lsn.edx \
    ../base/keys.pfk ../base/carddeck.bat ../base/clear.bat \
    ../base/user.txt

# Native 1.44MB physical images: libdsk maps head order; no 320K twist.
cdos86-1440.img: ../kernel/sysgen/ccpm.sys $(LARGE_COMMANDS) ../commands/pip/pip4.cmd blank1440.tmp Makefile
	cp blank1440.tmp $@.tmp
	cpmcp -T raw -f cpm86-1440 $@.tmp ../kernel/sysgen/ccpm.sys 0:CCPM.SYS
	cpmcp -T raw -f cpm86-1440 $@.tmp $(LARGE_COMMANDS) 0:
	cpmcp -T raw -f cpm86-1440 $@.tmp ../commands/pip/pip4.cmd 0:PIP.CMD
	cpmchattr -T raw -f cpm86-1440 $@.tmp s 0:BATCH.CMD
	cpmls -T raw -F -f cpm86-1440 $@.tmp '0:*.*'
	mv $@.tmp $@


# Development companion: native and DOS toolchains, deliberately no MBASIC.
DEV1440_COMMANDS = ../commands/ver/ver.cmd $(RUNZ80) ../dev/rasm86.cmd ../dev/link86.cmd ../dev/lib86.cmd \
    ../dev/xref86.cmd ../dev/sid86.cmd ../dev/cbas86.cmd ../dev/crun86.cmd \
    ../dev/pbasic.cmd ../dev/exe2bin.exe ../dev/mslib.exe ../dev/mslink.exe \
    ../dev/msmasm.exe ../commands/asm80/asm80.cmd ../commands/asm86/asm86.cmd \
    ../commands/ddt86/ddt86.cmd ../commands/gencmd/gencmd.cmd \
    ../commands/hexcom/hexcom.cmd ../commands/genccpm/genccpm.cmd \
    ../commands/ed/ed.cmd ../commands/submit/submit.cmd \
    ../commands/genldr/genldr.cmd

cdosdev-1440.img: $(DEV1440_COMMANDS) ../commands/pip/pip4.cmd blank1440.tmp Makefile
	cp blank1440.tmp $@.tmp
	cpmcp -T raw -f cpm86-1440 $@.tmp $(DEV1440_COMMANDS) 0:
	cpmcp -T raw -f cpm86-1440 $@.tmp ../commands/pip/pip4.cmd 0:PIP.CMD
	cpmls -T raw -F -f cpm86-1440 $@.tmp '0:*.*'
	mv $@.tmp $@

# CP/M 3 can preserve the byte count in the final 128-byte record. Check
# the exact number of records and the permitted NUL / Ctrl-Z padding.
test: all
	mkdir -p tests/work
	@set -e; trap '$(RM) -r tests/work' EXIT; \
	export TMPDIR="$(CURDIR)/tests/work" PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0; \
	for image in $(IMAGES); do \
	    echo "Verifying $$image"; \
	    case $$image in \
	      cdos86.img) sources='../kernel/sysgen/ccpm.sys $(SYSTEM_COMMANDS)' ;; \
	      cdostools.img) sources='$(TOOLS_COMMANDS)' ;; \
	      cdosdev.img) sources='$(DEV_COMMANDS)' ;; \
	      cdosmaint.img) sources='../kernel/sysgen/ccpm.sys $(MAINT_COMMANDS)' ;; \
	      cdosmenu.img) sources='$(MENU_COMMANDS)' ;; \
	      cdosdos.img) sources='$(DOS_COMMANDS)' ;; \
	      cdosextras.img) sources='$(EXTRAS_COMMANDS)' ;; \
	      cdosadmin.img) sources='$(ADMIN_COMMANDS)' ;; \
	      cdos86-1440.img) sources='../kernel/sysgen/ccpm.sys $(LARGE_COMMANDS)' ;; \
	      cdosdev-1440.img) sources='$(DEV1440_COMMANDS)' ;; \
	      *) echo "No payload list for $$image"; exit 1 ;; \
	    esac; \
	    case $$image in \
	        *-1440.img) \
	            disk=$$image; opts='-T raw -f cpm86-1440'; \
	            test "$$(wc -c < $$image)" -eq 1474560; \
	            for part in bootsect loader; do \
	                offset=0; if test "$$part" = loader; then offset=2304; fi; \
	                src=../commands/dskmaint/$$part.bin; \
	                dd if=$$image of=tests/work/part bs=1 skip=$$offset count=$$(wc -c < $$src | tr -d ' ') 2>/dev/null; \
	                cmp $$src tests/work/part; \
	            done; \
	            dd if=$$image of=tests/work/mark bs=1 skip=510 count=2 2>/dev/null; \
	            printf '\001\220' | cmp - tests/work/mark ;; \
	        *) \
	            disk=tests/work/disk.raw; opts='-f $(FORMAT)'; \
	            test "$$(wc -c < $$image)" -eq 327680; \
	            dd if=$$image of=tests/work/track bs=4096 count=1 2>/dev/null; \
	            cmp tests/work/track ../commands/dskmaint/boottrack.bin; \
	            $(TWIST) untwist $$image $$disk ;; \
	    esac; \
	    for source in $$sources $(PIP); do \
	        name=$${source##*/}; \
	        case $$name in pip4.cmd) name=PIP.CMD ;; esac; \
	        cpmcp $$opts $$disk 0:$$name tests/work/file; \
	        size=$$(wc -c < "$$source"); actual=$$(wc -c < tests/work/file); \
	        test "$$actual" -eq "$$size" || test "$$actual" -eq $$(((size+127)/128*128)) || { echo "$$image: $$name has $$actual bytes for $$size bytes of input"; exit 1; }; \
	        dd if=tests/work/file bs=$$((size+0)) count=1 2>/dev/null | cmp "$$source" -; \
	        tail -c +$$((size+1)) tests/work/file | tr -d '\000\032' > tests/work/padding; \
	        test ! -s tests/work/padding || { echo "$$image: bad padding on $$name"; exit 1; }; \
	    done; \
	    case $$image in \
	        cdos86*.img|cdosdos.img) cpmls $$opts -A $$disk 0:batch.cmd | grep -q '^....s.... batch.cmd$$' ;; \
	        cdosdev-1440.img) cpmls $$opts $$disk > tests/work/list; \
	            if grep -Ei '(^|[[:space:]])(mbasic\.cmd|mbasic\.com|ccpm\.sys)$$' tests/work/list; then exit 1; fi ;; \
	    esac; \
	done; \

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(RM) -r tests/work
	$(RM) blank320.tmp blank1440.tmp
	$(RM) cdos86base.img $(IMAGES) *.img.*.tmp *.img.tmp
