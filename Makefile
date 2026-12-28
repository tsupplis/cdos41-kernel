# Concurrent DOS 4.1 — local commands, kernel, boot track and disk distribution.
# all builds media; test verifies local components; dist packages the disk images.

DISKSZIP=disks.zip
DIST_DISKS=cdos86.img cdostools.img cdosdev.img cdosmaint.img cdosmenu.img cdosdos.img cdosextras.img cdosadmin.img cdos86-1440.img cdosdev-1440.img

.PHONY: all commands kernel media test clean xios-alt dist
.DELETE_ON_ERROR:

all: media
commands:
	$(MAKE) -C commands all

kernel: commands
	$(MAKE) -C kernel all

media: kernel
	$(MAKE) -C media all

xios-alt:
	$(MAKE) -C kernel xios-alt

# Tests may add fixtures, but must preserve built commands, kernels and boot
# disks. PL/I INITDIR and GENDEF can be built on demand outside the release.
SNAPSHOT = find commands kernel -type f \
    ! -path 'commands/*/tests/*' ! -path 'commands/initdir.pli/*' ! -path 'commands/gendef/*' \
    \( -name '*.cmd' -o -name '*.exe' -o -name '*.com' -o -name '*.hlp' \
    -o -name '*.bin' -o -name '*.con' -o -name '*.rsp' -o -name '*.sys' -o -name '*.img' \) \
    -exec cksum {} + | LC_ALL=C sort

# Packaging and interactive PCE sessions are independent of this suite.
test: commands tests/banner.txt tests/help.txt tests/fat-refusal.txt tests/test_window_color.py
	@set -e; for file in Makefile $$(find commands kernel media tests -name Makefile); do \
		grep -Eq '^\.PHONY:.*[[:space:]]test([[:space:]]|$$)' "$$file" && \
		test "$$(grep -c '^test:' "$$file")" -eq 1 && \
		! grep -Eq '^(check([-: ]|$$)|test-)' "$$file" || \
		{ echo "$$file: expected one phony test target"; exit 1; }; \
	done
	@bad=$$(find commands kernel media tests tools -path '*/tests/work' -prune -o \
		\( -type d -name test -o -type f -name '*.py' ! -path 'tools/pack_*.py' ! -name 'test_*.py' \
		   -o -type f -name 'test_*.py' ! -path '*/tests/*' ! -path 'tests/*' \) -print); \
	test -z "$$bad" || { echo "Use tests/ and prefix Python tests with test_"; echo "$$bad"; exit 1; }
	cmp commands/path/npath.lib kernel/rsp3/npath.lib
	cmp commands/path/npath.lib commands/batch/npath.lib
	$(MAKE) -C kernel test
	@mkdir -p tests/work
	@set -e; \
	trap '$(MAKE) -C tests clean || exit 1' EXIT; \
	before=$$($(SNAPSHOT)); \
	result=0; \
	$(MAKE) -C commands test && $(MAKE) -C tests && $(MAKE) -C tests test || result=$$?; \
	after=$$($(SNAPSHOT)); \
	if test "$$before" != "$$after"; then \
		echo "Test changed a build output or kernel disk"; \
		printf '%s\n' "$$before" > tests/work/before; \
		printf '%s\n' "$$after" | diff tests/work/before -; exit 1; \
	fi; \
	exit $$result

# Remove generated outputs only; preserve sources and reference files.
clean:
	$(MAKE) -C tests clean
	$(MAKE) -C commands clean
	$(MAKE) -C kernel clean
	$(MAKE) -C kernel/xios clean
	$(MAKE) -C media clean
	$(RM) $(DISKSZIP) $(DIST_DISKS)

# Re-enter after recursive builds, as in CCP/M, to refresh image timestamps.
dist: all
	$(MAKE) $(DISKSZIP)

$(DIST_DISKS): %: media/%
	cp $< $@

$(DISKSZIP): $(DIST_DISKS) LICENSE.md LICENSE-bis.md README.md ccp.md batch.md patches.md Makefile
	$(RM) $@
	COPYFILE_DISABLE=1 zip -X -j $@ $(DIST_DISKS) LICENSE.md LICENSE-bis.md README.md ccp.md batch.md patches.md
	unzip -t $@
