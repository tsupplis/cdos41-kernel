# CDOS integration inputs. FIDD is exercised only by its dedicated test.
export PYTHONPATH=$(CURDIR):$(CURDIR)/..
FIXTURES = work/os.img work/data.img work/bootdata.img $(DRIVERS) work/fiddmem.com $(MENU_DATA)
DISK_SIZES = 360 720 1200 1440
DISK_GEOMETRY = --format
DISK_INPUTS = $(COMMANDS)/dskmaint/dosbootx.bin
VIDEO_PROFILE = cdos41
VIDEO_SYMBOLS = ../kernel/con/squid.sym
VIDEO_FLAGS = -DCDOS
EXE_EXTRA = 18
LOAD_ERROR = Concurrent Error: Load Error
DIR_OPTIONS = --slash-options
MENU_BOOTS = work/os.img
MENU_DATA = work/menu-fat.img
MENU_OPTIONS = --first-window 1
RUN80_GUEST = 816/test_816.py
RUN80_INPUTS = work/data.img ../kernel/sysgen/ccpm.sys ../kernel/con/squid.sym

SYSTEM = ../commands/ver/ver.cmd ../commands/batch/batch.cmd ../commands/era/era.cmd \
    ../commands/chdir/chdir.cmd ../commands/mkdir/mkdir.cmd ../commands/rmdir/rmdir.cmd \
    ../commands/era/eraq.cmd ../commands/ren/ren.cmd ../commands/date/date.cmd \
    ../commands/sdir/sdir.cmd ../commands/show/show.cmd ../commands/set/set.cmd \
    ../commands/type/type.cmd ../commands/dir/dir.cmd ../commands/ed/ed.cmd \
    ../commands/rename/ren.exe ../commands/stop/stop.cmd
TOOLS = ../commands/run80/run80.cmd ../commands/putget/put.cmd ../commands/putget/get.cmd \
    ../commands/putget/rdr.cmd ../commands/era/era.cmd ../commands/window/window.cmd \
    ../commands/window/wmenu.cmd ../commands/systat/systat.cmd ../commands/submit/submit.cmd
PIP = ../commands/pip/pip4.cmd
DRIVERS = work/fidd127.sys work/fidd128.sys work/fidd129.sys work/fidd513.sys

RESULTS = work/cdos41_boot.ok work/fidd.ok \
    work/console_footprint.ok work/historical.ok work/pctmp_recovery.ok \
    work/pctmp_io.ok work/dos_stamp.ok work/dos_api.ok work/dos_console.ok \
    work/dos_switch.ok work/dos_handles.ok work/dos_redirection_config.ok work/cmdtail.ok \
    work/fat_recovery.ok work/fat_label_unit.ok work/fat_label_write_unit.ok work/fat_attributes_unit.ok \
    work/fat_delete_unit.ok work/pctmp_context.ok work/pctmp_critical.ok work/alias.ok \
    work/sdir.ok work/sdir_paths.ok work/type.ok work/show.ok \
    work/set.ok work/import.ok work/dir_options.ok \
    work/fat_batch.ok work/fat_case.ok work/pctmp_live.ok work/dos_stamp_live.ok \
    work/dos_api_live.ok work/dos_console_live.ok work/dos_handles_live.ok work/release_commands.ok \
    work/retcode108_chain.ok work/retcode108.ok work/dos_switch_live.ok \
    work/dos_alloc_live.ok work/cmdtail_live.ok work/native_shell.ok work/fat_label.ok \
    work/fat_label_edit.ok work/fat_attributes.ok work/hidden_files.ok work/cdos41_floppy_boot.ok

.PHONY: all test clean
include integration.mk

test: all $(RESULTS) $(SHARED)

work/menu-fat.img: $(COMMANDS)/window/wmenu.cmd Makefile | work
	mformat -C -i $@ -t 40 -h 2 -n 8 -c 2 ::
	mcopy -i $@ $< ::wmenu.cmd

work/os.img: $(KERNEL)/os.img $(SYSTEM) $(PIP) $(ORDER) $(ASSETS)/diskdefs Makefile integration.mk | work
	$(PYTHON) $(ORDER) untwist $< work/system.raw
	cd $(ASSETS) && cpmcp -f ccpm86-320 $(CURDIR)/work/system.raw $(abspath $(SYSTEM)) 0:
	cd $(ASSETS) && cpmcp -f ccpm86-320 $(CURDIR)/work/system.raw $(abspath $(PIP)) 0:PIP.CMD
	cd $(ASSETS) && cpmchattr -f ccpm86-320 $(CURDIR)/work/system.raw s 0:BATCH.CMD
	$(PYTHON) $(ORDER) twist work/system.raw $@

work/data.img: $(KERNEL)/blank.raw $(TOOLS) $(PIP) $(ORDER) $(ASSETS)/diskdefs Makefile integration.mk | work
	cp $< work/tools.raw
	cd $(ASSETS) && cpmcp -f ccpm86-320 $(CURDIR)/work/tools.raw $(abspath $(TOOLS)) 0:
	cd $(ASSETS) && cpmcp -f ccpm86-320 $(CURDIR)/work/tools.raw $(abspath $(PIP)) 0:PIP.CMD
	$(PYTHON) $(ORDER) twist work/tools.raw $@

work/bootdata.img: work/field.cmd work/memerr.cmd ../commands/sysdisk/sysdisk.cmd $(KERNEL)/blank.raw $(ORDER) Makefile
	cp $(KERNEL)/blank.raw work/bootdata.raw
	cd $(ASSETS) && cpmcp -f ccpm86-320 $(CURDIR)/work/bootdata.raw $(abspath $(filter %.cmd,$^)) 0:
	$(PYTHON) $(ORDER) twist work/bootdata.raw $@

work/fidd%.sys: ../kernel/rsp3/tests/fidd.asm Makefile | work
	nasm -f bin -DRECORDS=$* $< -o $@

work/fiddmem.com: fiddmem.asm Makefile | work
	nasm -f bin $< -o $@

work/cdos41_boot.ok: work/bootdata.img

# FIDD has its own boot and driver tests. No production commands run on this profile.
work/fidd.ok: $(KERNEL)/fidd.img $(DRIVERS) work/fiddmem.com | work
	$(PYTHON) test_console_footprint.py ../kernel/sysgen/ccpmfidd.sys --confid 1
	@set -e; for records in missing 127 128 129 513; do $(PYTHON) test_confidd.py $$records; done
	touch $@

work/disks.ok: work/floppy-bios.ok
work/floppy-bios.ok: FORCE test_floppy_bios.py $(KERNEL)/os.img $(KERNEL)/pce.cfg | work
	@set -e; for size in $(DISK_SIZES); do \
	    $(PYTHON) test_floppy_bios.py --format $$size --kernel "$(KERNEL)" --pce "$(PCE)"; \
	done
	touch $@

work/type.ok: work/os.img work/data.img
	$(PYTHON) test_type.py
	$(PYTHON) test_type.py --passwords
	$(PYTHON) test_type.py --large
	touch $@

work/show.ok: work/os.img work/data.img
	$(PYTHON) test_show.py
	$(PYTHON) test_show.py --no-label
	$(PYTHON) test_show.py --create
	$(PYTHON) test_show.py --access
	touch $@

work/set.ok: work/os.img work/data.img
	$(PYTHON) test_set.py
	$(PYTHON) test_set.py --stamps
	$(PYTHON) test_set.py --passwords
	touch $@

work/import.ok: work/os.img work/data.img
	$(PYTHON) test_import.py era
	$(PYTHON) test_import.py ren
	$(PYTHON) test_import.py systat
	touch $@

work/retcode108_chain.ok: work/os.img work/data.img
	$(PYTHON) retcode108/test_retcode108_chain.py
	touch $@

work/retcode108.ok: work/os.img work/data.img
	$(PYTHON) retcode108/test_retcode108.py
	touch $@

work/hidden_files.ok: work/os.img work/data.img
	$(PYTHON) test_hidden_files.py dos-attr
	$(PYTHON) test_hidden_files.py delete
	$(PYTHON) test_hidden_files.py list
	touch $@
