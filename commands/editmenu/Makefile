# EDITMENU — Aztec C, small-model CP/M-86 command.
CC=aztec43_acc
CFLAGS=-target=cpm86 -Ospeed -squeeze -I.
TOOLS=editmenu.cmd
OBJECTS=fdraw.o iosubs.o medattr.o medfld.o medmain.o medscr.o medscr1.o medscr2.o medscr3.o medscr4.o menuio.o menusub.o scrsubs.o wmsubs.o wwcallm.o

# Aztec can return success after a warning. Check compiler, assembler and
# linker output while preserving diagnostics and tool failures.
define aztec
@echo "$(CC) $(1)"
@output=$$($(CC) $(1) 2>&1); status=$$?; \
 printf '%s\n' "$$output" | awk '{print} tolower($$0) ~ /(^|[ :])warning([ :]|$$)/ {warn=1} END {exit warn}'; \
 test $$? -eq 0 && test $$status -eq 0
endef

.PHONY: all check clean
.DELETE_ON_ERROR:
all: $(TOOLS)

$(TOOLS): $(OBJECTS)
	$(call aztec,-target=cpm86 -o $@ $(OBJECTS))

%.o: %.c Makefile $(wildcard *.h)
	$(call aztec,$(CFLAGS) -c -o $@ $<)

%.o: %.asm Makefile
	$(call aztec,-target=cpm86 -c -o $@ $<)

check: all
	cmdinfo $(TOOLS)

clean:
	$(RM) $(OBJECTS) $(TOOLS)
