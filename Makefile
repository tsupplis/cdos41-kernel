# Concurrent DOS 4.1 — local commands, kernel, boot track and disk distribution.
# all builds media; check verifies outputs; dist packages the disk images.

DISKSZIP=disks.zip
DIST_DISKS=cdos86.img cdostools.img cdosdev.img cdosmaint.img cdosmenu.img cdosdos.img cdosextras.img cdosadmin.img cdos86-1440.img cdosdev-1440.img

.PHONY: all commands kernel media check check-pce test clean xios-alt check-aliases dist check-dist check-redirection check-sdir check-type check-show check-set check-wmenu check-era check-ren check-systat check-window check-help check-dir-options check-batch-live check-help-live check-fat-batch check-fat-case check-rtc
.DELETE_ON_ERROR:

all: media
commands:
	$(MAKE) -C commands all

kernel: commands
	$(MAKE) -C kernel all

media: kernel
	$(MAKE) -C media all

.PHONY: chkcpmfs-live-images
chkcpmfs-live-images: kernel
	$(MAKE) -C media cdos86.img

xios-alt:
	$(MAKE) -C kernel xios-alt

check: all
	cmp commands/path/npath.lib kernel/rsp3/npath.lib
	cmp commands/path/npath.lib commands/batch/npath.lib
	python3 tools/test_graphics_unit.py cdos41
	@set -e; for f in kernel/con/*.con kernel/rsp?/*.rsp; do cmdinfo $$f; done
	$(MAKE) -C commands check
	$(MAKE) -C kernel/sysgen check
	python3 tools/test_console_footprint.py
	python3 tools/test_console_footprint.py kernel/sysgen/ccpmfidd.sys --confid 1
	$(MAKE) -C kernel/rsp3 check
	$(MAKE) -C kernel/con check-cursor check-rtc
	python3 tools/test_historical.py
	python3 tools/test_pctmp_recovery.py
	python3 tools/test_pctmp_io.py
	python3 tools/test_dos_stamp.py
	python3 tools/test_dos_api.py
	python3 tools/test_dos_console.py
	python3 tools/test_dos_switch.py
	python3 tools/test_dos_handles.py
	python3 tools/test_dos_redirection_config.py
	python3 tools/test_cmdtail.py
	python3 commands/batch/test/test_batch_expand_unit.py
	python3 commands/batch/test/test_batch_string_unit.py
	python3 commands/batch/test/test_batch_for_unit.py
	python3 commands/batch/test/test_batch_call_unit.py
	python3 tools/test_fat_recovery.py
	python3 tools/test_fat_label_unit.py
	python3 tools/test_fat_label_write_unit.py
	python3 tools/test_fat_attributes_unit.py
	python3 tools/test_fat_delete_unit.py
	python3 tools/test_pctmp_context.py
	python3 tools/test_pctmp_critical.py
	$(MAKE) -C media check

check-pce: all
	$(MAKE) -C media check-pce
	python3 tools/test_confidd.py

test: all
	$(MAKE) -C media test
# Remove generated outputs only; preserve sources and reference files.
clean:
	$(MAKE) -C commands clean
	$(MAKE) -C kernel clean
	$(MAKE) -C kernel/xios clean
	$(MAKE) -C media clean
	$(RM) $(DISKSZIP) $(DIST_DISKS)

check-aliases: all
	python3 tools/test_alias.py

# Re-enter after recursive builds, as in CCP/M, to refresh image timestamps.
dist: all
	$(MAKE) $(DISKSZIP)

$(DIST_DISKS): %: media/%
	cp $< $@

$(DISKSZIP): $(DIST_DISKS) LICENSE.md LICENSE-bis.md README.md ccp.md batch.md patches.md Makefile
	$(RM) $@
	COPYFILE_DISABLE=1 zip -X -j $@ $(DIST_DISKS) LICENSE.md LICENSE-bis.md README.md ccp.md batch.md patches.md

check-dist: dist
	unzip -t $(DISKSZIP)

check-redirection: all
	python3 commands/putget/test/test_redirection.py
	python3 commands/putget/test/test_dos_redirection.py

check-sdir: all
	python3 tools/test_sdir.py
	python3 tools/test_sdir_paths.py

check-type: all
	python3 tools/test_type.py
	python3 tools/test_type.py --passwords
	python3 tools/test_type.py --large

check-show: all
	python3 tools/test_show.py
	python3 tools/test_show.py --no-label
	python3 tools/test_show.py --create
	python3 tools/test_show.py --access

check-set: all
	python3 tools/test_set.py
	python3 tools/test_set.py --stamps
	python3 tools/test_set.py --passwords

check-wmenu: all
	python3 tools/test_cdos41_wmenu.py

check-era: all
	python3 tools/test_import.py era

check-ren: all
	python3 tools/test_import.py ren

check-systat: all
	python3 tools/test_import.py systat

check-window: all
	$(MAKE) -C commands/window check livetest.cmd
	python3 tools/test_window.py
	python3 tools/test_window_color.py

check-help: all
	python3 commands/helphlp/test/test_help.py

check-dir-options: all
	python3 tools/test_dir_options.py

check-batch-live: all
	python3 commands/batch/test/test_batch.py

check-help-live: all
	python3 commands/help/test/test_help_live.py

check-fat-batch: all
	python3 tools/test_fat_batch.py

# Mixed-case FAT names, modern case flags, PIP open-list lifetime and ERA.
check-fat-case: all
	python3 tools/test_fat_case.py

check-rtc: kernel
	$(MAKE) -C kernel/con check-rtc

.PHONY: check-setenv
check-setenv: all
	$(MAKE) -C media cdos86base.img
	python3 commands/setenv/test/test_setenv.py

# Execute historical recovery regressions against the locally built components.
.PHONY: check-historical
check-historical: kernel
	python3 tools/test_historical.py
	python3 tools/test_pctmp_recovery.py
	python3 tools/test_pctmp_io.py
	python3 tools/test_dos_stamp.py
	python3 tools/test_dos_api.py
	python3 tools/test_dos_console.py
	python3 tools/test_dos_switch.py
	python3 tools/test_dos_handles.py
	python3 tools/test_dos_redirection_config.py
	python3 tools/test_fat_recovery.py
	python3 tools/test_fat_label_unit.py
	python3 tools/test_fat_label_write_unit.py
	python3 tools/test_pctmp_context.py
	python3 tools/test_pctmp_critical.py

# Real DOS loaders and PSP services in a disposable PCE boot.
.PHONY: check-pctmp-live
check-pctmp-live: all
	python3 tools/test_pctmp_live.py
	python3 tools/test_dos_stamp_live.py
	python3 tools/test_dos_api_live.py
	python3 tools/test_dos_console_live.py
	python3 tools/test_dos_handles_live.py

# Compare original and rebuilt commands on disposable CP/M and FAT media.
.PHONY: check-release-commands
check-release-commands: all
	python3 tools/test_release_commands.py
	python3 commands/datetime/test/test_date.py

.PHONY: check-dskmaint-live
check-dskmaint-live: all
	@set -e; for size in 360 720 1200 1440; do python3 commands/dskmaint/test/test_dskmaint_live.py --format $$size; done

.PHONY: check-run80 check-retcode check-chain retcode-media
PCE ?= pce-ibmpc
check-run80: retcode-media
	@set -e; for cpu in 8088 v20 v30; do python3 tools/816/test_816.py --pce "$(PCE)" --cpu $$cpu; done

retcode-media: media
	$(MAKE) -C media cdos86base.img

check-chain: retcode-media
	python3 tools/retcode108/test_retcode108_chain.py

check-retcode: retcode-media
	python3 tools/retcode108/test_retcode108.py

# Same independent loader fixtures in CCP/M and CDOS; disposable PCE disks only.
.PHONY: check-exe
check-exe: retcode-media
	python3 tools/test_exe_header.py

# Version-query and CON raw/cooked handle semantics; disposable PCE media.
.PHONY: check-dos-console
check-dos-console: all
	python3 tools/test_dos_console.py
	python3 tools/test_dos_console_live.py

# Enhanced EGA/VGA drawing; NASM fixtures and disposable PCE disks only.
.PHONY: check-graphics
check-graphics: all
	python3 tools/test_graphics_unit.py cdos41
	python3 tools/test_cdos41_graphics.py
	python3 tools/test_cdos41_graphics.py ega
	python3 tools/test_cdos41_graphics.py cga
	python3 tools/test_cdos41_graphics.py egamono
	python3 tools/test_cdos41_graphics.py hgc

# DOS option-prefix state, EXEC and launch persistence on disposable media.
.PHONY: check-dos-switch
check-dos-switch: all
	python3 tools/test_dos_switch.py
	python3 tools/test_dos_switch_live.py

# Allocation-info and free-space drive validation; disposable PCE disks only.
.PHONY: check-dos-allocation
check-dos-allocation: all
	python3 tools/test_pctmp_io.py
	python3 tools/test_dos_alloc_live.py

# TREE and the deliberately small shell/BATCH language; disposable disks only.
.PHONY: check-tree check-batch-language
check-tree: all
	python3 commands/tree/test/test_tree.py
check-batch-language: all
	python3 commands/batch/test/test_batch_language.py

.PHONY: check-cmdtail
check-cmdtail: all
	python3 tools/test_cmdtail.py
	python3 tools/test_cmdtail_live.py

# Native BATCH return status; parent observes actual BDOS 108 results.
.PHONY: check-batch-exit
check-batch-exit: all
	python3 commands/batch/test/exit_check.py

.PHONY: check-batch-expand
check-batch-expand: all
	python3 commands/batch/test/test_batch_expand_unit.py
	python3 commands/batch/test/test_batch_expand.py

.PHONY: check-native-shell
check-native-shell: all
	python3 tools/test_native_shell.py

.PHONY: check-batch-if
check-batch-if: all
	python3 commands/batch/test/test_batch_if.py

.PHONY: check-fat-labels
check-fat-labels: all
	python3 tools/test_fat_label_unit.py
	python3 tools/test_fat_label_write_unit.py
	python3 tools/test_fat_label.py
	python3 tools/test_fat_label_edit.py

.PHONY: check-batch-strings
check-batch-strings: all
	python3 commands/batch/test/test_batch_string_unit.py
	python3 commands/batch/test/test_batch_string.py

.PHONY: check-batch-status
check-batch-status: all
	python3 commands/batch/test/test_batch_string_unit.py
	python3 commands/batch/test/test_batch_status.py

.PHONY: check-batch-for
check-batch-for: all
	python3 commands/batch/test/test_batch_for_unit.py
	python3 commands/batch/test/test_batch_for.py

.PHONY: check-batch-call
check-batch-call: all
	python3 commands/batch/test/test_batch_call_unit.py
	python3 commands/batch/test/test_batch_call.py

.PHONY: check-fat-attributes
check-fat-attributes: all
	python3 tools/test_fat_attributes_unit.py
	python3 tools/test_fat_attributes.py

.PHONY: check-hidden-files
check-hidden-files: all
	python3 tools/test_hidden_files.py dos-attr
	python3 tools/test_fat_delete_unit.py
	python3 tools/test_hidden_files.py delete
	python3 tools/test_hidden_files.py list

# Raw floppy maintenance checks; live tests use disposable images only.
.PHONY: check-disk check-disk-live
check-disk:
	$(MAKE) -C commands/disk check

check-disk-live: all
	@set -e; for size in 360 720 1200 1440; do python3 tools/test_cdos41_disk_commands_live.py --format $$size; done

.PHONY: check-dform-live
check-dform-live: all
	@set -e; for size in 360 720 1200 1440; do python3 commands/dform/test/test_dform_live.py --format $$size; done

.PHONY: check-floppy-bios
check-floppy-bios: all
	@set -e; for size in 360 720 1200 1440; do python3 tools/test_floppy_bios.py --format $$size; done

.PHONY: check-floppy-boot
check-floppy-boot: all
	python3 tools/test_cdos41_floppy_boot.py

.PHONY: check-options
check-options: all
	python3 -B tools/test_option_combinations.py

.PHONY: check-text40
check-text40: all
	python3 tools/test_cdos41_graphics.py cga text40
	python3 tools/test_cdos41_graphics.py ega text40
	python3 tools/test_cdos41_graphics.py vga text40

.PHONY: check-hercules
check-hercules: all
	python3 tools/test_graphics_unit.py cdos41
	python3 tools/test_cdos41_graphics.py hgc hercules
	python3 tools/test_cdos41_graphics.py mda hercules
	python3 tools/test_cdos41_graphics.py hgc
	python3 tools/test_cdos41_graphics.py mda
