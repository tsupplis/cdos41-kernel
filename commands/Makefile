# Enabled only after the local source build has passed.
SUBDIRS=ver genccpm pip asm86 gencmd submit batch chdir \
    mkdir rmdir sysdisk chset initdir help helphlp ddt86 \
    function dredix copymenu editmenu printmgr dsp dskmaint dform \
    genldr loadccpm redos copy datetime erase path rename setenv \
    asm80 era ren systat window date sdir show hexcom print set type dir ed disk putget setport hdmaint stop setup n spl chkcpmfs chkdosfs tree echo fm run80 runz80

CMDS=ver/ver.cmd genccpm/genccpm.cmd asm86/asm86.cmd ddt86/ddt86.cmd gencmd/gencmd.cmd submit/submit.cmd batch/batch.cmd \
    chdir/chdir.cmd mkdir/mkdir.cmd rmdir/rmdir.cmd sysdisk/sysdisk.cmd chset/chset.cmd \
    initdir/initdir.cmd era/eraq.cmd help/help.cmd function/function.cmd dredix/dredix.cmd \
    copymenu/copymenu.cmd editmenu/editmenu.cmd printmgr/printmgr.cmd dsp/dsp.cmd dskmaint/dskmaint.cmd dform/dform.cmd \
    genldr/genldr.cmd pip/pip4.cmd \
    asm80/asm80.cmd era/era.cmd ren/ren.cmd systat/systat.cmd \
    window/window.cmd window/wmenu.cmd date/date.cmd sdir/sdir.cmd show/show.cmd \
    hexcom/hexcom.cmd print/print.cmd set/set.cmd type/type.cmd dir/dir.cmd ed/ed.cmd \
    disk/dcopy.cmd disk/dcomp.cmd putget/put.cmd putget/get.cmd putget/rdr.cmd setport/setport.cmd hdmaint/hdmaint.cmd stop/stop.cmd setup/setup.cmd n/n.cmd spl/spl.cmd chkcpmfs/chkcpmfs.cmd chkdosfs/chkdosfs.cmd tree/tree.cmd echo/echo.cmd setenv/setenv.cmd path/path.cmd \
    fm/fm.cmd run80/run80.cmd runz80/runz80.cmd
DOS_EXES=copy/copy.exe datetime/date.exe datetime/time.exe erase/erase.exe rename/ren.exe

.PHONY: all check clean
.DELETE_ON_ERROR:

all clean:
	set -e; for d in $(SUBDIRS); do \
		$(MAKE) -C $$d $@; \
	done

check: all
	set -e; for d in $(SUBDIRS); do $(MAKE) -C $$d check; done
	set -e; for f in $(CMDS); do cmdinfo $$f; done
	@set -e; for f in $(DOS_EXES); do \
		python3 -c "import struct, sys; from pathlib import Path; \
			p = Path(sys.argv[1]); data = p.read_bytes(); \
			assert data[:2] == b'MZ', f'{p}: expected MZ header'; \
			assert sum(w for w, in struct.iter_unpack('<H', data)) & 0xffff == 0, f'{p}: invalid LINK86 checksum'" "$$f"; \
	done
	python3 -c "from pathlib import Path; assert Path('loadccpm/loadccpm.com').read_bytes()[0]==0xe9, 'Expected LOADCCPM entry JMP'"
