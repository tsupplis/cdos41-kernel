# Build in dependency order. Only the independent test suites can run in parallel.
SUBDIRS=ver genccpm pip asm86 gencmd submit batch chdir \
    mkdir rmdir sysdisk chset initdir help helphlp ddt86 \
    function dredix copymenu editmenu printmgr dsp dskmaint dform \
    genldr loadccpm redos copy datetime erase path rename setenv \
    asm80 era ren systat window date sdir show hexcom print set type dir ed disk putget setport hdmaint stop setup n spl chkcpmfs chkdosfs tree echo fm run80 runz80
TEST_ONLY=initdir.pli

.PHONY: all test clean
.DELETE_ON_ERROR:

all clean:
	set -e; for d in $(SUBDIRS); do \
		$(MAKE) -C $$d $@; \
	done

# Exercise tools and alternate implementations without adding them to the release.
SUITES = $(addsuffix /tests,$(SUBDIRS) $(TEST_ONLY))
.PHONY: $(SUITES)
test: $(SUITES)
$(SUITES):
	@echo "Testing commands/$(@D)"
	$(MAKE) -C $(@D) test
	@echo "Passed commands/$(@D)"
